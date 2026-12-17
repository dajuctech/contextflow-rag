from contextflow_rag.generation.bedrock_client import generate

for question in (
    "In general, what does a warranty cover?",
    "What exactly is TechMart's refund window, in days?",
):
    print(
        {
            "question": question,
            **generate(question, "Answer accurately. Say when evidence is missing."),
        }
    )
