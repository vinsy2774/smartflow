from sqlalchemy import select
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.project import Project
from app.models.user import User
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse
)


router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def create_project(
    project_data: ProjectCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):

    # Create a new project object
    new_project = Project(
        name=project_data.name,
        description=project_data.description,
        owner_id=current_user.id
    )

    # Save the project in PostgreSQL
    try:
        db.add(new_project)
        db.commit()
        db.refresh(new_project)

    except SQLAlchemyError:
        db.rollback()
        raise

    return new_project

@router.get(
    "",
    response_model=list[ProjectResponse],
    status_code=status.HTTP_200_OK
)
def get_projects(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):
    statement = (
        select(Project)
        .where(Project.owner_id == current_user.id)
        .order_by(Project.created_at.desc())
    )

    projects = db.scalars(statement).all()

    return projects

@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_200_OK
)
def get_project(
    project_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):

    statement = (
        select(Project)
        .where(
            Project.id == project_id,
            Project.owner_id == current_user.id
        )
    )

    project = db.scalar(statement)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    return project

@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_200_OK
)
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)]
):

    # Find the project belonging to the current user
    statement = (
        select(Project)
        .where(
            Project.id == project_id,
            Project.owner_id == current_user.id
        )
    )

    project = db.scalar(statement)

    # Reject missing or unauthorized projects
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Extract only the fields provided by the user
    update_data = project_data.model_dump(
        exclude_unset=True
    )

    # Update the project attributes
    for field, value in update_data.items():
        setattr(project, field, value)

    # Save the changes
    try:
        db.commit()
        db.refresh(project)

    except SQLAlchemyError:
        db.rollback()
        raise

    return project