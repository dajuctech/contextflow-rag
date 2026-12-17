"""Optional paid comparison; does not change the local embedding column or settings."""

import json

from contextflow_rag.embeddings.local import validate_vector
from contextflow_rag.generation.bedrock_client import get_bedrock_client

response = get_bedrock_client().invoke_model(
    modelId="amazon.titan-embed-text-v2:0",
    contentType="application/json",
    accept="application/json",
    body=json.dumps(
        {
            "inputText": "Return unused products within 30 days.",
            "dimensions": 1024,
            "normalize": True,
        }
    ),
)
result = json.loads(response["body"].read())
vector = validate_vector(result["embedding"], dimension=1024)
print(
    {
        "model": "amazon.titan-embed-text-v2:0",
        "dimensions": len(vector),
        "input_tokens": result["inputTextTokenCount"],
    }
)
