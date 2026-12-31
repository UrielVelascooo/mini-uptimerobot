import time
import httpx
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.monitor import Monitor
from app.models.ping_log import PingLog


def check_monitor(db: Session, monitor: Monitor, timeout: float = 10.0) -> PingLog:
    """Hace una petición GET al monitor y guarda el resultado en ping_logs."""
    start = time.perf_counter()
    status_code = None
    is_up = False
    error_message = None

    try:
        response = httpx.get(monitor.url, timeout=timeout, follow_redirects=True)
        status_code = response.status_code
        # Consideramos "arriba" cualquier código 2xx o 3xx
        is_up = 200 <= status_code < 400
    except httpx.TimeoutException:
        error_message = f"Timeout después de {timeout}s"
    except httpx.RequestError as exc:
        error_message = str(exc)

    elapsed_ms = int((time.perf_counter() - start) * 1000)

    log = PingLog(
        monitor_id=monitor.id,
        status_code=status_code,
        response_time_ms=elapsed_ms,
        is_up=is_up,
        error_message=error_message,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def run_once() -> None:
    """Revisa una sola vez todos los monitores activos."""
    db = SessionLocal()
    try:
        monitors = db.query(Monitor).filter(Monitor.is_active == True).all()
        if not monitors:
            print("No hay monitores activos para revisar.")
            return

        for monitor in monitors:
            log = check_monitor(db, monitor)
            estado = "UP" if log.is_up else "DOWN"
            print(
                f"[{estado}] {monitor.name} ({monitor.url}) "
                f"- status={log.status_code} - {log.response_time_ms}ms"
                + (f" - error={log.error_message}" if log.error_message else "")
            )
    finally:
        db.close()


def run_forever(interval_seconds: int = 30) -> None:
    """Corre el chequeo de monitores en bucle automático."""
    print(f"Worker iniciado. Revisando monitores cada {interval_seconds}s... (Ctrl+C para detener)")
    while True:
        try:
            run_once()
        except Exception as exc:
            print(f"[ERROR en el worker] {exc}")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    run_forever(interval_seconds=30)