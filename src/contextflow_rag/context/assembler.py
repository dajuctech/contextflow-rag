import json


def assemble(hits: list[dict], *, max_bytes: int) -> dict:
    if max_bytes < 0:
        raise ValueError("Negative context budget")
    sources: dict[str, dict] = {}
    included: list[dict] = []
    contents = set()
    for hit in hits:
        chunk_id, content = hit["chunk_id"], hit["content"].strip()
        if chunk_id in sources or not content or content in contents:
            continue
        item = {"source_id": chunk_id, "text": content}
        candidate = json.dumps(included + [item], ensure_ascii=False)
        if len(candidate.encode("utf-8")) > max_bytes:
            continue  # omit a whole passage; never cut evidence in half
        sources[chunk_id] = dict(hit)
        contents.add(content)
        included.append(item)
    context = json.dumps(included, ensure_ascii=False) if included else ""
    return {"context": context, "sources": sources, "bytes": len(context.encode("utf-8"))}
