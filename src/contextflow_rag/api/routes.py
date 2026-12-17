import json
from decimal import Decimal

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy import text

from contextflow_rag.api import services
from contextflow_rag.api.dependencies import get_principal, human_user
from contextflow_rag.api.schemas import (
    ChatRequest,
    ChatResponse,
    DocumentPatch,
    EvaluationRequest,
    FeedbackRequest,
    KnowledgeBaseCreate,
    PermissionUpdate,
    SearchRequest,
    SearchResponse,
    UserUpdate,
)
from contextflow_rag.core.access import require_manager
from contextflow_rag.core.config import get_settings
from contextflow_rag.core.exceptions import NotFound, PermissionDenied
from contextflow_rag.core.telemetry import audit
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine
from contextflow_rag.embeddings.persist import finish_job
from contextflow_rag.ingestion.pipeline import stage_document
from contextflow_rag.rag.history import recent_history, save_exchange
from contextflow_rag.rag.orchestrator import answer_question
from contextflow_rag.retrieval.queries import Filters, product_search, retrieve

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/ready")
def ready():
    with get_engine().connect() as connection:
        connection.execute(text("SELECT 1")).scalar_one()
        known = connection.execute(
            text("""
            SELECT COUNT(*) FROM document_chunks c JOIN documents d ON d.id=c.document_id
            WHERE d.id='DOC001' AND c.document_version=d.version AND d.status='ready'
              AND FTS_MATCH_WORD('refund',c.content)
        """)
        ).scalar_one()
    if not known or get_settings().app_env != "local":
        raise HTTPException(503, "Readiness checks are incomplete")
    return {"status": "ready", "scope": "database and known full-text probe; no model call"}


@router.get("/products")
def products(
    category: str | None = Query(default=None, max_length=64),
    max_price: Decimal | None = Query(default=None, ge=0, allow_inf_nan=False),
    min_ram: int | None = Query(default=None, ge=0, le=1024),
    in_stock: bool = False,
    limit: int = Query(default=20, ge=1, le=100),
    principal: Principal = Depends(human_user),
):
    return {
        "results": product_search(
            category=category, max_price=max_price, min_ram=min_ram, in_stock=in_stock, limit=limit
        )
    }


@router.get("/knowledge-bases")
def knowledge_bases(principal: Principal = Depends(human_user)):
    return {"results": services.list_kbs(principal)}


@router.post("/knowledge-bases", status_code=201)
def create_knowledge_base(body: KnowledgeBaseCreate, principal: Principal = Depends(human_user)):
    return services.create_kb(principal, body)


@router.get("/documents")
def documents(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    principal: Principal = Depends(human_user),
):
    return {
        "results": services.list_documents(principal, limit, offset),
        "limit": limit,
        "offset": offset,
    }


@router.post("/documents/upload")
def upload(
    file: UploadFile = File(...),
    knowledge_base_id: str = Form(..., max_length=64),
    document_id: str | None = Form(default=None, pattern=r"^[A-Za-z0-9_-]{1,64}$"),
    title: str | None = Form(default=None, max_length=255),
    category: str | None = Form(default=None, max_length=64),
    principal: Principal = Depends(human_user),
):
    require_manager(principal)
    try:
        raw = file.file.read(get_settings().max_file_bytes + 1)
        result = stage_document(
            raw,
            file.filename or "unnamed",
            principal,
            knowledge_base_id=knowledge_base_id,
            document_id=document_id,
            title=title,
            category=category,
        )
        if result["job_id"]:
            result = finish_job(result["job_id"], principal)
        return result
    finally:
        file.file.close()


@router.get("/documents/{document_id}")
def document(document_id: str, principal: Principal = Depends(human_user)):
    return services.inspect_document(principal, document_id)


@router.patch("/documents/{document_id}")
def patch_document(
    document_id: str, body: DocumentPatch, principal: Principal = Depends(human_user)
):
    return services.patch_document(principal, document_id, body)


@router.delete("/documents/{document_id}")
def delete_document(document_id: str, principal: Principal = Depends(human_user)):
    return services.delete_document(principal, document_id)


@router.get("/ingestion/jobs/{job_id}")
def job(job_id: str, principal: Principal = Depends(human_user)):
    return services.get_job(principal, job_id)


@router.post("/search/{method}", response_model=SearchResponse)
def search(method: str, body: SearchRequest, principal: Principal = Depends(get_principal)):
    filters = body.filters()
    if principal.role == "agent_service":
        if filters.knowledge_base_id not in {None, "techmart-public"}:
            raise PermissionDenied("Service identity can search only techmart-public")
        filters.knowledge_base_id = "techmart-public"
    return {
        "method": method,
        "results": retrieve(
            method, body.query, principal, filters=filters, top_k=body.top_k or get_settings().top_k
        ),
    }


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, principal: Principal = Depends(human_user)):
    history = recent_history(principal, body.conversation_id) if body.conversation_id else []
    result = answer_question(
        body.question,
        principal,
        top_k=body.top_k or get_settings().top_k,
        filters=Filters(knowledge_base_id=body.knowledge_base_id),
        history=history,
        product_filters=body.product_filters.model_dump() if body.product_filters else None,
    )
    return save_exchange(principal, body.conversation_id, body.question, result)


@router.get("/conversations/{conversation_id}/messages")
def messages(conversation_id: str, principal: Principal = Depends(human_user)):
    return {"results": recent_history(principal, conversation_id)}


@router.post("/feedback")
def feedback(body: FeedbackRequest, principal: Principal = Depends(human_user)):
    return services.feedback(principal, body)


@router.post("/evaluations")
def evaluation(body: EvaluationRequest, principal: Principal = Depends(human_user)):
    from contextflow_rag.evaluation.runner import run_evaluation

    return run_evaluation(
        principal, generate_answers=body.generate_answers, top_k=body.top_k or get_settings().top_k
    )


@router.get("/evaluations/{run_id}")
def evaluation_result(run_id: str, principal: Principal = Depends(human_user)):
    require_manager(principal)
    with get_engine().connect() as connection:
        run = (
            connection.execute(text("SELECT * FROM evaluation_runs WHERE id=:id"), {"id": run_id})
            .mappings()
            .first()
        )
        if run is None:
            raise NotFound("Evaluation not found")
        rows = (
            connection.execute(
                text("SELECT result FROM evaluation_results WHERE run_id=:id"), {"id": run_id}
            )
            .scalars()
            .all()
        )
    return {
        "id": run_id,
        "configuration": json.loads(run["configuration"]),
        "summary": json.loads(run["summary"]),
        "cases": [json.loads(row) for row in rows],
    }


@router.get("/dashboard")
def dashboard(principal: Principal = Depends(human_user)):
    kbs = services.list_kbs(principal)
    with get_engine().connect() as connection:
        counts = (
            connection.execute(
                text("""
            SELECT COUNT(DISTINCT d.id) AS documents,COUNT(c.id) AS chunks
            FROM documents d JOIN document_permissions p ON p.knowledge_base_id=d.knowledge_base_id
            LEFT JOIN document_chunks c ON c.document_id=d.id AND c.document_version=d.version
            WHERE p.role=:role AND p.can_read=TRUE
        """),
                {"role": principal.role},
            )
            .mappings()
            .one()
        )
        activity = connection.execute(
            text("""
            SELECT COUNT(*) FROM retrieval_logs WHERE user_id=:id
        """),
            {"id": principal.user_id},
        ).scalar_one()
    return {
        **dict(counts),
        "knowledge_bases": len(kbs),
        "my_retrieval_requests": activity,
        "status": "local learning application",
    }


@router.get("/settings")
def settings(principal: Principal = Depends(human_user)):
    return services.settings_view(principal)


@router.get("/admin/users")
def users(principal: Principal = Depends(human_user)):
    if principal.role != "admin":
        raise PermissionDenied("Administrator required")
    with get_engine().connect() as connection:
        return {
            "results": [
                dict(row)
                for row in connection.execute(
                    text("SELECT id,role,active FROM users ORDER BY id")
                ).mappings()
            ]
        }


@router.patch("/admin/users/{user_id}")
def update_user(user_id: str, body: UserUpdate, principal: Principal = Depends(human_user)):
    if principal.role != "admin" or user_id == principal.user_id:
        raise PermissionDenied("Administrator may edit another user only")
    with get_engine().begin() as connection:
        result = connection.execute(
            text("UPDATE users SET role=:role,active=:active WHERE id=:id"),
            {"id": user_id, **body.model_dump()},
        )
        if result.rowcount == 0:
            raise NotFound("User not found")
        audit(connection, principal.user_id, "user_updated", user_id)
    return {"updated": True}


@router.put("/knowledge-bases/{kb}/permissions/{role}")
def permission(
    kb: str, role: str, body: PermissionUpdate, principal: Principal = Depends(human_user)
):
    return services.update_permission(principal, kb, role, body)


@router.get("/audit")
def audit_records(
    limit: int = Query(default=20, ge=1, le=100), principal: Principal = Depends(human_user)
):
    if principal.role not in {"admin", "auditor"}:
        raise PermissionDenied("Administrator or auditor required")
    with get_engine().connect() as connection:
        return {
            "results": [
                dict(row)
                for row in connection.execute(
                    text("SELECT * FROM audit_events ORDER BY created_at DESC LIMIT :limit"),
                    {"limit": limit},
                ).mappings()
            ]
        }


@router.get("/me")
def me(principal: Principal = Depends(human_user)):
    return {"user_id": principal.user_id, "role": principal.role}
