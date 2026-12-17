from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.admin_application import AdminApplication
from app.models.clinic import Clinic
from app.models.enums import ApplicationStatus, UserRole
from app.models.profile import AdminProfile
from app.models.user import User
from app.schemas.application import (
    AdminApplicationCreate,
    AdminApplicationReview,
)


def create_application(
    db: Session,
    user: User,
    application_data: AdminApplicationCreate,
) -> AdminApplication:
    if user.role != UserRole.PATIENT:
        raise ValueError("Only patients can submit applications")

    if user.admin_profile is not None:
        raise ValueError("User is already a clinic administrator")

    pending_application = db.scalars(
        select(AdminApplication).where(
            AdminApplication.user_id == user.id,
            AdminApplication.status == ApplicationStatus.PENDING,
        )
    ).first()

    if pending_application:
        raise ValueError("You already have a pending application")

    if application_data.clinic_id is not None:
        clinic = db.get(Clinic, application_data.clinic_id)

        if clinic is None:
            raise ValueError("Clinic not found")

        clinic_id = clinic.id
        clinic_name = clinic.name
        clinic_address = clinic.address
        clinic_phone = clinic.phone

    else:
        clinic_id = None
        clinic_name = application_data.clinic_name
        clinic_address = application_data.clinic_address
        clinic_phone = application_data.clinic_phone

    application = AdminApplication(
        user_id=user.id,
        clinic_id=clinic_id,
        clinic_name=clinic_name,
        clinic_address=clinic_address,
        clinic_phone=clinic_phone,
    )

    try:
        db.add(application)
        db.commit()
        db.refresh(application)

        return application

    except Exception:
        db.rollback()
        raise


def get_user_applications(
    db: Session,
    user_id: int,
) -> list[AdminApplication]:
    statement = (
        select(AdminApplication)
        .where(AdminApplication.user_id == user_id)
        .order_by(AdminApplication.created_at.desc())
    )

    return list(db.scalars(statement).all())


def get_all_applications(
    db: Session,
    application_status: ApplicationStatus | None = None,
) -> list[AdminApplication]:
    statement = select(AdminApplication)

    if application_status is not None:
        statement = statement.where(
            AdminApplication.status == application_status
        )

    statement = statement.order_by(
        AdminApplication.created_at.desc()
    )

    return list(db.scalars(statement).all())


def review_application(
    db: Session,
    application_id: int,
    reviewer_id: int,
    review_data: AdminApplicationReview,
) -> AdminApplication | None:
    application = db.get(AdminApplication, application_id)

    if application is None:
        return None

    if application.status != ApplicationStatus.PENDING:
        raise ValueError("Application has already been reviewed")

    if review_data.status not in [
        ApplicationStatus.APPROVED,
        ApplicationStatus.REJECTED,
    ]:
        raise ValueError("Invalid application review status")

    if review_data.status == ApplicationStatus.REJECTED:
        rejection_reason = (
            review_data.rejection_reason.strip()
            if review_data.rejection_reason
            else ""
        )

        if not rejection_reason:
            raise ValueError("Rejection reason is required")

    else:
        if review_data.rejection_reason:
            raise ValueError(
                "Rejection reason cannot be provided when approving"
            )

        rejection_reason = None

    try:
        if review_data.status == ApplicationStatus.APPROVED:
            applicant = db.get(User, application.user_id)

            if applicant is None:
                raise ValueError("Applicant not found")

            if applicant.role != UserRole.PATIENT:
                raise ValueError(
                    "Applicant is no longer eligible for approval"
                )

            if applicant.admin_profile is not None:
                raise ValueError(
                    "Applicant is already a clinic administrator"
                )

            if application.clinic_id is not None:
                clinic = db.get(Clinic, application.clinic_id)

                if clinic is None:
                    raise ValueError("Clinic not found")

            else:
                clinic = Clinic(
                    name=application.clinic_name,
                    address=application.clinic_address,
                    phone=application.clinic_phone or "",
                )

                db.add(clinic)
                db.flush()

            applicant.role = UserRole.ADMIN

            admin_profile = AdminProfile(
                user_id=applicant.id,
                clinic_id=clinic.id,
            )

            db.add(admin_profile)

        application.status = review_data.status
        application.reviewed_by = reviewer_id
        application.reviewed_at = datetime.now(timezone.utc)
        application.rejection_reason = rejection_reason

        db.commit()
        db.refresh(application)

        return application

    except Exception:
        db.rollback()
        raise
