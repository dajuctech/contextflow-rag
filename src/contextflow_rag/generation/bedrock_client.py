from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.exceptions import GenerationError


@lru_cache
def get_bedrock_client():
    settings = get_settings()
    if not settings.aws_region or not settings.bedrock_text_model_id:
        raise GenerationError("Configure the Bedrock model and region first")
    session = boto3.Session(
        profile_name=settings.aws_profile or None, region_name=settings.aws_region
    )
    return session.client(
        "bedrock-runtime",
        config=Config(
            connect_timeout=10,
            read_timeout=60,
            retries={"mode": "standard", "total_max_attempts": 3},
        ),
    )


def generate(user_text: str, system_prompt: str) -> dict:
    settings = get_settings()
    # Byte count is a conservative guard for this text-only request, with wrapper headroom.
    # It is not an exact token count. Choose model_context_tokens for the actual model.
    upper_budget = len((system_prompt + user_text).encode("utf-8")) + 512
    if upper_budget + settings.max_output_tokens > settings.model_context_tokens:
        raise GenerationError("Request exceeds the conservative model-input budget")
    try:
        response = get_bedrock_client().converse(
            modelId=settings.bedrock_text_model_id,
            system=[{"text": system_prompt}],
            messages=[{"role": "user", "content": [{"text": user_text}]}],
            inferenceConfig={"maxTokens": settings.max_output_tokens, "temperature": 0.2},
        )
    except (BotoCoreError, ClientError) as exc:
        raise GenerationError("Model service unavailable; check the server learning log") from exc
    return {
        "answer": "".join(
            block.get("text", "") for block in response["output"]["message"]["content"]
        ),
        "usage": response.get("usage", {}),
        "stop_reason": response.get("stopReason"),
    }
