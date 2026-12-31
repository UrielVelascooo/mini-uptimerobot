from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.monitor import Monitor
from app.models.user import User
from app.schemas.monitor import MonitorCreate, MonitorUpdate, MonitorPatch
from app.models.ping_log import PingLog

def list_monitor_logs(db: Session, monitor_id: int, user: User, limit: int = 50) -> list[PingLog]:
    monitor = get_monitor(db, monitor_id, user)
    return (
        db.query(PingLog)
        .filter(PingLog.monitor_id == monitor.id)
        .order_by(PingLog.checked_at.desc())
        .limit(limit)
        .all()
    )

def _get_monitor_or_404(db: Session, monitor_id: int) -> Monitor:
    monitor = db.query(Monitor).filter(Monitor.id == monitor_id).first()
    if not monitor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Monitor no encontrado")
    return monitor


def _check_ownership(monitor: Monitor, user: User) -> None:
    if monitor.owner_id != user.id and user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para acceder a este monitor",
        )


def list_monitors(db: Session, user: User) -> list[Monitor]:
    if user.role == "admin":
        return db.query(Monitor).all()
    return db.query(Monitor).filter(Monitor.owner_id == user.id).all()


def get_monitor(db: Session, monitor_id: int, user: User) -> Monitor:
    monitor = _get_monitor_or_404(db, monitor_id)
    _check_ownership(monitor, user)
    return monitor


def create_monitor(
    db: Session, data: MonitorCreate, user: User, idempotency_key: str | None = None
) -> Monitor:
    if idempotency_key:
        existing = db.query(Monitor).filter(Monitor.idempotency_key == idempotency_key).first()
        if existing:
            return existing

    monitor = Monitor(
        name=data.name,
        url=str(data.url),
        interval_seconds=data.interval_seconds,
        owner_id=user.id,
        idempotency_key=idempotency_key,
    )
    db.add(monitor)
    db.commit()
    db.refresh(monitor)
    return monitor


def replace_monitor(db: Session, monitor_id: int, data: MonitorUpdate, user: User) -> Monitor:
    monitor = get_monitor(db, monitor_id, user)
    monitor.name = data.name
    monitor.url = str(data.url)
    monitor.interval_seconds = data.interval_seconds
    monitor.is_active = data.is_active
    db.commit()
    db.refresh(monitor)
    return monitor


def patch_monitor(db: Session, monitor_id: int, data: MonitorPatch, user: User) -> Monitor:
    monitor = get_monitor(db, monitor_id, user)
    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(monitor, field, str(value) if field == "url" and value is not None else value)
    db.commit()
    db.refresh(monitor)
    return monitor


def delete_monitor(db: Session, monitor_id: int, user: User) -> None:
    monitor = get_monitor(db, monitor_id, user)
    db.delete(monitor)
    db.commit()