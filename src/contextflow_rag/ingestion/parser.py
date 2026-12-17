import csv
import io
import json
import re
from dataclasses import dataclass
from pathlib import Path

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.exceptions import IngestionError

SUPPORTED = {".pdf", ".txt", ".md", ".csv", ".json"}
MAX_SECTIONS = 5000
MAX_TEXT_CHARS = 2_000_000


@dataclass(frozen=True)
class Section:
    text: str
    page: int | None = None
    heading: str | None = None
    record_id: str | None = None


def validate_file(raw: bytes, filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED:
        raise IngestionError("Supported formats: PDF, TXT, MD, CSV, JSON")
    if not raw or len(raw) > get_settings().max_file_bytes:
        raise IngestionError("File is empty or exceeds 10 MiB")
    return suffix


def parse_file(path: Path) -> list[Section]:
    raw = path.read_bytes()
    suffix = validate_file(raw, path.name)
    try:
        if suffix == ".pdf":
            from pypdf import PdfReader

            pdf_reader = PdfReader(io.BytesIO(raw))
            if pdf_reader.is_encrypted or len(pdf_reader.pages) > 500:
                raise IngestionError("Encrypted PDF or more than 500 pages")
            sections = [
                Section(page.extract_text() or "", page=i)
                for i, page in enumerate(pdf_reader.pages, 1)
            ]
        else:
            content = raw.decode("utf-8-sig")
            if suffix == ".csv":
                csv_reader = csv.DictReader(io.StringIO(content))
                if not csv_reader.fieldnames or len(set(csv_reader.fieldnames)) != len(
                    csv_reader.fieldnames
                ):
                    raise IngestionError("CSV requires unique column headings")
                sections = []
                for number, row in enumerate(csv_reader, 2):
                    if None in row or any(value is None for value in row.values()):
                        raise IngestionError("Malformed CSV row")
                    sections.append(
                        Section(json.dumps(row, ensure_ascii=False), record_id=f"csv-row:{number}")
                    )
                    if len(sections) > MAX_SECTIONS:
                        raise IngestionError("Too many CSV records")
            elif suffix == ".json":
                value = json.loads(content)
                records = value if isinstance(value, list) else [value]
                sections = [
                    Section(json.dumps(item, ensure_ascii=False), record_id=f"json-record:{number}")
                    for number, item in enumerate(records, 1)
                ]
            elif suffix == ".md":
                sections = []
                heading = None
                lines: list[str] = []
                for line in content.splitlines():
                    if re.match(r"^#{1,6}\s+", line):
                        if lines:
                            sections.append(Section("\n".join(lines), heading=heading))
                        heading, lines = line.lstrip("#").strip()[:255], [line]
                    else:
                        lines.append(line)
                if lines:
                    sections.append(Section("\n".join(lines), heading=heading))
            else:
                sections = [Section(content)]
        sections = [section for section in sections if section.text.strip()]
        if not sections:
            raise IngestionError("No extractable text; scanned PDFs need a separate OCR step")
        if len(sections) > MAX_SECTIONS or sum(len(s.text) for s in sections) > MAX_TEXT_CHARS:
            raise IngestionError("Extracted content exceeds the workshop limits")
        return sections
    except IngestionError:
        raise
    except Exception as exc:
        # Do not expose parser messages, file content or absolute paths to an API caller.
        raise IngestionError(
            "Malformed file or text encoding; expected UTF-8 for text formats"
        ) from exc
