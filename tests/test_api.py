import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.database import Base, get_db

# Base de datos SQLite temporal solo para pruebas
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_uptimerobot.db"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Le decimos a FastAPI que use la BD de prueba en lugar de la real
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    """Crea las tablas antes de los tests y las borra al terminar."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_root_redirects_to_docs():
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


def test_monitores_requires_auth():
    response = client.get("/monitores")
    assert response.status_code == 401


def test_full_auth_and_monitor_crud():
    # 1. Registrar usuario
    register_res = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"},
    )
    assert register_res.status_code in (200, 201)

    # 2. Iniciar sesión (OAuth2 usa form-data con 'username' y 'password')
    login_res = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Crear un monitor
    create_res = client.post(
        "/monitores",
        json={"name": "Google Test", "url": "https://www.google.com"},
        headers=headers,
    )
    assert create_res.status_code in (200, 201)
    monitor_id = create_res.json()["id"]

    # 4. Listar monitores
    list_res = client.get("/monitores", headers=headers)
    assert list_res.status_code == 200
    assert any(m["id"] == monitor_id for m in list_res.json())

    # 5. Borrar el monitor creado
    delete_res = client.delete(f"/monitores/{monitor_id}", headers=headers)
    assert delete_res.status_code in (200, 204)