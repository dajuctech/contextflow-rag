from dataclasses import dataclass

ROLES = ("customer", "employee", "knowledge_manager", "admin", "auditor", "agent_service")


@dataclass(frozen=True)
class Principal:
    user_id: str
    role: str
