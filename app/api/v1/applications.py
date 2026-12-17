from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.db.session import get_db
from app.models.enums import ApplicationStatus, UserRole
from app.models.user import User
from app.schemas.application import (
    AdminApplicationCreate,
    AdminApplicationResponse,
    AdminApplicationReview,
)
from app.services.application import (
    create_application,
    get_user_applications,
    get_all_applications,
    review_application,
)


router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
)


@router.post(
    "/",
    response_model=AdminApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_application_endpoint(
    application_data: AdminApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.PATIENT)),
):
    try:
        return create_application(db, current_user, application_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.get(
    "/my",
    response_model=list[AdminApplicationResponse],
)
def get_my_applications_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.PATIENT, UserRole.ADMIN)
),
):
    return get_user_applications(db, current_user.id)


@router.get(
    "/",
    response_model=list[AdminApplicationResponse],
)
def get_all_applications_endpoint(
    application_status: ApplicationStatus | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.VERIFICATION_STAFF)
    ),
):
    return get_all_applications(db, application_status)


@router.patch(
    "/{application_id}/review",
    response_model=AdminApplicationResponse,
)
def review_application_endpoint(
    application_id: int,
    review_data: AdminApplicationReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.VERIFICATION_STAFF)
    ),
):
    try:
        application = review_application(
            db,
            application_id,
            current_user.id,
            review_data,
        )

        if application is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application not found",
            )

        return application

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )
