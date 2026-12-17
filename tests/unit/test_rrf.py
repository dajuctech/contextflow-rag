from contextflow_rag.retrieval.rrf import fuse


def test_two_votes_win():
    ranked = fuse([[{"chunk_id": "A"}, {"chunk_id": "B"}], [{"chunk_id": "B"}]])
    assert ranked[0]["chunk_id"] == "B"
