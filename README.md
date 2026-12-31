# Mini-UptimeRobot

![CI - Tests y Docker](https://github.com/UrielVelascooo/mini-uptimerobot/actions/workflows/ci.yml/badge.svg)

API de monitoreo de disponibilidad (*Uptime*) construida con **FastAPI**, **SQLAlchemy (SQLite)**, un **worker en segundo plano**, **Docker** y un pipeline de **CI/CD con GitHub Actions**.

Permite registrar usuarios con autenticación JWT, gestionar URLs a monitorear y registrar automáticamente el estado y tiempo de respuesta de cada sitio.

## Características

- **Autenticación segura:** Registro e inicio de sesión con tokens JWT (`OAuth2`).
- **CRUD de monitores:** Crea, lista y elimina URLs protegidas por usuario.
- **Worker independiente:** Servicio en segundo plano que realiza pings periódicos y guarda los registros en la base de datos sin bloquear la API.
- **Contenedorización:** Configuración lista con `Dockerfile` y `docker-compose.yml` con persistencia de datos mediante volúmenes.
- **Testing automatizado:** Pruebas de integración con `pytest` y `httpx` usando una base de datos temporal aislada.
- **CI/CD:** Flujo en GitHub Actions que ejecuta los tests y valida el build de la imagen Docker en cada `push` o `pull_request`.

## Estructura del proyecto

```text
mini-uptimerobot/
├── .github/workflows/
│   └── ci.yml              # Pipeline de CI (pytest + Docker build)
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── routes/
│   │       ├── auth.py     # Registro y login
│   │       └── monitors.py # CRUD de monitores
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── db/
│   │   └── database.py
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── workers/
│   │   └── ping_worker.py  # Worker de monitoreo
│   └── main.py
├── tests/
│   └── test_api.py         # Pruebas automatizadas
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── pytest.ini
└── requirements.txt
```

## Cómo ejecutarlo

### 1. Configurar variables de entorno

Copia el archivo de ejemplo y ajusta tu `SECRET_KEY`:

```bash
cp .env.example .env
```

### 2. Con Docker Compose (recomendado)

Levanta tanto la API como el worker con un solo comando:

```bash
docker compose up --build
```

La API estará disponible en `[http://127.0.0.1:8000](http://127.0.0.1:8000)` (redirige automáticamente a la documentación interactiva en `/docs`).

### 3. En entorno local (sin Docker)

```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
fastapi dev app/main.py
```

## Ejecutar pruebas

```bash
python -m pytest -v
```

Las pruebas usan una base de datos SQLite temporal mediante `dependency_overrides` para no modificar tus datos reales.

## Endpoints principales

| Método | Endpoint | Descripción | Auth |
| :--- | :--- | :--- | :---: |
| `GET` | `/` | Redirige a `/docs` (Swagger UI) | No |
| `POST` | `/auth/register` | Registra un nuevo usuario | No |
| `POST` | `/auth/login` | Inicia sesión y devuelve el `access_token` | No |
| `GET` | `/monitores` | Lista los monitores del usuario autenticado | Sí |
| `POST` | `/monitores` | Crea un nuevo monitor | Sí |
| `DELETE` | `/monitores/{id}` | Elimina un monitor existente | Sí |