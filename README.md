# Folio - Practica 2 PW2

Aplicacion de gestion de libreria con frontend **Svelte 5 + Vite** y backend **FastAPI + SQLAlchemy + SQLite**.

La practica 2 sustituye el backend original por un backend Python manteniendo el contrato que consume el frontend: rutas bajo `/api`, autenticacion JWT y objetos con `_id` en productos y usuarios.

## Ejecutar con Docker

Requiere Docker Desktop en ejecucion.

```bash
docker compose up --build -d
```

| Servicio | URL |
| --- | --- |
| Frontend | http://localhost:8080 |
| Backend | http://localhost:3000 |
| Documentacion API | http://localhost:3000/docs |

Para parar la aplicacion:

```bash
docker compose down
```

Docker usa imagenes construidas y volumenes nombrados para persistir la base SQLite y las imagenes subidas.

## Credenciales

| Usuario | Contrasena | Rol |
| --- | --- | --- |
| `admin` | `admin123` | admin |
| `user` | `user123` | user |

## Funcionalidades principales

- Login y registro con JWT.
- Registro publico siempre con rol `user`.
- Listado publico de productos.
- CRUD de productos solo para administradores.
- Subida y servido de portadas desde `/uploads`.
- Gestion de usuarios desde zona admin.
- Edicion del propio perfil para usuarios autenticados.
- Validacion estricta de entrada con respuestas 422 estructuradas.
- Manejo global de errores de dominio, validacion y base de datos.
- Persistencia real con SQLite y patron repositorio.

## Estructura

```text
backend/
  app/
    core/          configuracion, seguridad JWT y handlers de errores
    db/            engine, sesiones e inicializacion de SQLite
    models/        modelos SQLAlchemy
    repositories/  acceso a datos
    routers/       endpoints HTTP
    schemas/       validacion Pydantic
    services/      logica de negocio
    main.py        aplicacion FastAPI
  tests/           tests de API
  scripts/         smoke test de despliegue

frontend/
  src/
    components/    componentes Svelte
    pages/         pantallas principales
    services/      cliente API
    lib/           estado global
```

El flujo del backend es:

```text
router -> service -> repository -> model -> SQLite
```

## Endpoints principales

La API esta montada en `/api`. Las rutas privadas usan la cabecera:

```text
Authorization: Bearer <token>
```

| Metodo | Endpoint | Acceso |
| --- | --- | --- |
| `POST` | `/api/login` | publico |
| `POST` | `/api/register` | publico |
| `GET` | `/api/productos` | publico |
| `GET` | `/api/productos?name=texto` | publico |
| `POST` | `/api/productos` | admin |
| `PUT` | `/api/productos/{id}` | admin |
| `DELETE` | `/api/productos/{id}` | admin |
| `GET` | `/api/users` | admin |
| `POST` | `/api/users` | admin |
| `PUT` | `/api/users/{id}` | admin o usuario propio |
| `DELETE` | `/api/users/{id}` | admin |
| `GET` | `/uploads/{filename}` | publico |

## Desarrollo local

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 3000
```

Antes de arrancar en local, revisa `.env` y cambia `JWT_SECRET`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

El frontend local queda en http://localhost:5173 y usa el proxy de Vite para comunicarse con el backend en http://localhost:3000.

## Comprobaciones

Desde `backend/`:

```bash
python -m pytest -q
```

Con la aplicacion desplegada en Docker:

```bash
docker compose exec -T backend pytest -q
docker compose exec -T backend python scripts/deploy_smoke_test.py
```

El documento de uso de IA esta en:

```text
uso-ia.md
```
