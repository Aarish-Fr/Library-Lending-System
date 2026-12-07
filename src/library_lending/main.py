from fastapi import FastAPI

from library_lending.authors.router import router as author_router
from library_lending.users.router import router as user_router
from library_lending.core.error_handlers import register_error_handlers

def create_app() -> FastAPI:

    app = FastAPI(
        title       = "Library Lending API",
        version     = "0.1.0",
        description = "Modular Library Lending Application built with Clean Architecture"
    )

    # plugging in the global exception handlers:
    register_error_handlers(app)

    # mounting the feature routers onto the application
    app.include_router(author_router)
    app.include_router(user_router)

    # Health check
    @app.get("/health", tags=["Health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return app

app = create_app()