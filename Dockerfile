# Lab defaults. Record reviewed image digests before any hosted deployment.
FROM ghcr.io/astral-sh/uv:0.13.15 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /uvx /bin/
WORKDIR /app
RUN useradd --create-home --uid 10001 learner && chown learner:learner /app
COPY --chown=learner:learner . /app
RUN mkdir -p /app/data/raw /home/learner/.cache/huggingface && chown -R learner:learner /app/data /home/learner/.cache
USER learner
ENV UV_LINK_MODE=copy HF_HOME=/home/learner/.cache/huggingface
RUN uv sync --locked --no-dev
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000 8501
CMD ["uvicorn", "contextflow_rag.main:app", "--host", "0.0.0.0", "--port", "8000"]
