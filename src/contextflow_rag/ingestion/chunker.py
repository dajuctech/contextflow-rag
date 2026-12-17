import unicodedata

CHUNKING_REVISION = "chars800-overlap100-v1"


def clean_text(raw: str) -> str:
    raw = unicodedata.normalize("NFC", raw).replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(" ".join(line.split()) for line in raw.split("\n")).strip()


def chunk_text(raw: str, *, max_chars: int = 800, overlap: int = 100) -> list[str]:
    if max_chars <= 0 or not 0 <= overlap < max_chars:
        raise ValueError("Require max_chars > 0 and 0 <= overlap < max_chars")
    content = clean_text(raw)
    pieces = []
    start = 0
    while start < len(content):
        end = min(start + max_chars, len(content))
        if end < len(content):
            for marker in ("\n\n", "\n", ". ", " "):
                cut = content.rfind(marker, start + max_chars // 2, end)
                if cut != -1:
                    end = cut + len(marker)
                    break
        piece = content[start:end].strip()
        if piece:
            pieces.append(piece)
        if end == len(content):
            break
        start = max(end - overlap, start + 1)
    return pieces
