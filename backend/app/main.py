"""FastAPI entrypoint with GraphQL endpoint."""
from contextlib import asynccontextmanager
from typing import Any, Dict
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from strawberry.fastapi import GraphQLRouter

from app.database import connect_to_mongo, close_mongo_connection
from app.graphql_schema import schema
from app.auth_router import router as auth_router
from app.twilio_webhook import router as twilio_router
from app.notify_router import router as notify_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


app = FastAPI(
    title="Agentic Volunteer Coordinator API",
    description="Backend API for medical camp volunteer coordination",
    version="0.1.0",
    lifespan=lifespan,
    swagger_ui_init_oauth={
        "usePkceWithAuthorizationCodeGrant": False,
        "clientId": "swagger-ui",
    },
    swagger_ui_oauth2_redirect_url="/docs/oauth2-redirect",
)


def custom_openapi() -> Dict[str, Any]:
    """Custom OpenAPI schema with proper OAuth2 configuration for Swagger UI."""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    
    # Add OAuth2 security scheme for Swagger UI
    # Use /auth/token endpoint which accepts form data (OAuth2 password flow compatible)
    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2PasswordBearer": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "tokenUrl": "/auth/token",
                    "scopes": {}
                }
            },
            "description": "Login with email (as username) and password to get access token. Use /auth/login for JSON-based login."
        }
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

# Mount GraphQL endpoint
# GET /graphql - Serves GraphQL UI/Playground
# POST /graphql - Standard GraphQL endpoint (query + variables)
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")

# Mount authentication router
app.include_router(auth_router, prefix="/auth", tags=["auth"])

# Mount Twilio webhook router
app.include_router(twilio_router, prefix="/twilio", tags=["twilio"])

# Mount notification router
app.include_router(notify_router, prefix="/notify", tags=["notifications"])


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Simple endpoint that returns server status without accessing the database.
    Used for monitoring and load balancer health checks.
    
    Returns:
        JSON response: {"status": "ok"}
        
    Status Code:
        200 OK
    """
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

