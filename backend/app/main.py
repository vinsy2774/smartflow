from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.api.routes.auth import router as auth_router
from app.api.routes.projects import router as projects_router

from app.db.dependencies import get_db


app = FastAPI(title="SmartFlow API")


@app.get("/")
def root():
    return {"message": "Welcome to SmartFlow API"}


@app.get("/health/db")
def database_health(db: Annotated[Session, Depends(get_db)]):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable"
        )

app = FastAPI(title="SmartFlow API")

app.include_router(auth_router)
app.include_router(projects_router)