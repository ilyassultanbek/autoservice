"""Өзгерістер журналы: кім, не, қашан."""
import json

from sqlalchemy.orm import Session

from .models import AuditLog


def write_audit(db: Session, actor: str, action: str, entity: str,
                entity_id: int, details: dict | None = None) -> None:
    # commit-ті шақыратын функция өзі жасайды — негізгі өзгеріспен бірге сақталады
    db.add(AuditLog(
        actor=actor,
        action=action,
        entity=entity,
        entity_id=entity_id,
        details=json.dumps(details, ensure_ascii=False, default=str) if details else None,
    ))
