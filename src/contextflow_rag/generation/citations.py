import json

from pydantic import BaseModel, ConfigDict, Field, ValidationError

ABSTENTION = "I don't have that information in TechMart's knowledge base."


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=600)
    source_id: str = Field(min_length=1, max_length=96)
    quote: str = Field(min_length=8, max_length=800)


class ModelAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    abstain: bool
    claims: list[Claim] = Field(max_length=8)


def validate_output(raw: str, sources: dict[str, dict]) -> dict:
    try:
        parsed = ModelAnswer.model_validate(json.loads(raw))
    except (ValueError, ValidationError):
        return {"answer": ABSTENTION, "citations": [], "status": "invalid_output"}
    if parsed.abstain or not parsed.claims:
        return {"answer": ABSTENTION, "citations": [], "status": "abstained"}
    citations, sentences = {}, []
    for claim in parsed.claims:
        source = sources.get(claim.source_id)
        quote = " ".join(claim.quote.split())
        if (
            source is None
            or quote not in " ".join(source["content"].split())
            or "[" in claim.text
            or "]" in claim.text
        ):
            return {"answer": ABSTENTION, "citations": [], "status": "invalid_citation"}
        sentences.append(f"{claim.text.strip()} [{claim.source_id}]")
        citations[claim.source_id] = {
            "chunk_id": claim.source_id,
            "document_id": source["document_id"],
            "title": source["title"],
            "document_version": source["document_version"],
            "page_number": source.get("page_number"),
            "section": source.get("section"),
            "source_record_id": source.get("source_record_id"),
            "passage": source["content"],
        }
    # Membership and exact-quote checks do NOT prove that a quote entails the claim.
    return {
        "answer": "\n\n".join(sentences),
        "citations": list(citations.values()),
        "status": "success",
    }
