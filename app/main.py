from fastapi.openapi.utils import get_openapi
from fastapi import FastAPI
from app.database import engine, Base
from app.users.models import User
from app.auth.models import AuthSession
from app.tasks.models import Task
from app.users.router import router as users_router
from app.auth.router import router as auth_router
from app.tasks.router import router as tasks_router

app = FastAPI(title="Task Manager API", version="1.0.0")
app.include_router(users_router)
app.include_router(auth_router)
app.include_router(tasks_router)

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Task Manager API",
        version="1.0.0",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
        },
        "CookieAuth": {
            "type": "apiKey",
            "in": "cookie",
            "name": "access_token",
        }
    }
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi