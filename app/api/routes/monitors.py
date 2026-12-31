from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.monitor import MonitorCreate, MonitorUpdate, MonitorPatch, MonitorResponse
from app.services import monitor_service
from fastapi import Query
from app.schemas.ping_log import PingLogResponse

router = APIRouter(prefix="/monitores", tags=["Monitores"])


@router.get("/{monitor_id}/logs", response_model=list[PingLogResponse])
def get_monitor_logs(
    monitor_id: int,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return monitor_service.list_monitor_logs(db, monitor_id, current_user, limit=limit)


@router.get("", response_model=list[MonitorResponse])
def list_monitors(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return monitor_service.list_monitors(db, current_user)


@router.post("", response_model=MonitorResponse, status_code=status.HTTP_201_CREATED)
def create_monitor(
    data: MonitorCreate,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return monitor_service.create_monitor(db, data, current_user, idempotency_key)


@router.get("/{monitor_id}", response_model=MonitorResponse)
def get_monitor(
    monitor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return monitor_service.get_monitor(db, monitor_id, current_user)


@router.put("/{monitor_id}", response_model=MonitorResponse)
def replace_monitor(
    monitor_id: int,
    data: MonitorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return monitor_service.replace_monitor(db, monitor_id, data, current_user)


@router.patch("/{monitor_id}", response_model=MonitorResponse)
def patch_monitor(
    monitor_id: int,
    data: MonitorPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return monitor_service.patch_monitor(db, monitor_id, data, current_user)


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_monitor(
    monitor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    monitor_service.delete_monitor(db, monitor_id, current_user)