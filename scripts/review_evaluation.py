"""Persist human judgements; never label citation membership as semantic support."""

import argparse
import csv
import json
from pathlib import Path

from sqlalchemy import text

from contextflow_rag.core.access import principal_for, require_manager
from contextflow_rag.database.connection import get_engine
from contextflow_rag.evaluation.metrics import mean_available

parser = argparse.ArgumentParser()
parser.add_argument("run_id")
parser.add_argument("--reviews", type=Path, required=True)
args = parser.parse_args()
require_manager(principal_for("admin-demo"))
with args.reviews.open(encoding="utf-8", newline="") as handle:
    reviews = list(csv.DictReader(handle))
if not reviews:
    raise ValueError("Add genuine reviewed case rows before saving judgements")
fields = ("groundedness_human", "citation_support_human", "answer_correct_human")
with get_engine().begin() as connection:
    run = connection.execute(
        text("SELECT summary FROM evaluation_runs WHERE id=:id"), {"id": args.run_id}
    ).scalar_one()
    for review in reviews:
        scores = {name: float(review[name]) for name in fields}
        if any(not 0 <= score <= 1 for score in scores.values()):
            raise ValueError("Human scores must be finite values between 0 and 1")
        raw = connection.execute(
            text("""
            SELECT result FROM evaluation_results WHERE run_id=:run AND case_id=:case
        """),
            {"run": args.run_id, "case": review["case_id"]},
        ).scalar_one()
        row = {**json.loads(raw), **scores}
        if row.get("answer") is None:
            raise ValueError("Only generated-answer cases can receive answer judgements")
        connection.execute(
            text("""
            UPDATE evaluation_results SET result=:result WHERE run_id=:run AND case_id=:case
        """),
            {"result": json.dumps(row), "run": args.run_id, "case": review["case_id"]},
        )
    rows = [
        json.loads(raw)
        for raw in connection.execute(
            text("SELECT result FROM evaluation_results WHERE run_id=:run"), {"run": args.run_id}
        ).scalars()
    ]
    summary = {**json.loads(run), **{name: mean_available(rows, name) for name in fields}}
    connection.execute(
        text("UPDATE evaluation_runs SET summary=:summary WHERE id=:id"),
        {"id": args.run_id, "summary": json.dumps(summary)},
    )
print(
    "Human judgements saved; inspect the run and record reviewer/rubric/version in your learning log"
)
