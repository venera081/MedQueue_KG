from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.appointment import AppointmentResponse, DoctorAppointmentResponse

from app.schemas.doctor import (
    DoctorAccountCreate,
    DoctorCreate,
    DoctorUpdate,
    DoctorResponse,
)
from app.services.appointments import (
    get_doctor_appointments,
    complete_doctor_appointment,
)
from app.models.profile import DoctorProfile

from app.services.doctor import (
    create_doctor_account,
    create_doctor,
    get_doctors,
    get_doctor_by_id,
    get_doctor_by_user_id,
    update_doctor,
    delete_doctor,
)


router = APIRouter(
    prefix="/doctors",
    tags=["Doctors"],
)

@router.post(
    "/accounts",
    response_model=DoctorResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_doctor_account_endpoint(
    doctor_data: DoctorAccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    doctor, error = create_doctor_account(db, doctor_data)

    if error == "email_exists":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists",
        )

    if error == "clinic_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found",
        )

    if error == "specialization_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Specialization not found",
        )

    return doctor


@router.post(
    "/",
    response_model=DoctorResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_doctor_endpoint(
    doctor_data: DoctorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    doctor, error = create_doctor(db, doctor_data)

    if error == "user_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if error == "user_not_doctor":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User does not have DOCTOR role",
        )

    if error == "user_inactive":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive",
        )

    if error == "profile_exists":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Doctor profile already exists",
        )

    if error == "clinic_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found",
        )

    if error == "specialization_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Specialization not found",
        )

    return doctor


@router.get(
    "/",
    response_model=list[DoctorResponse],
)
def get_doctors_endpoint(
    db: Session = Depends(get_db),
):
    return get_doctors(db)

@router.get(
    "/me",
    response_model=DoctorResponse,
)
def get_my_doctor_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.DOCTOR)),
):
    doctor = get_doctor_by_user_id(db, current_user.id)

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor profile not found",
        )

    return doctor

@router.get(
    "/me/appointments",
    response_model=list[DoctorAppointmentResponse],
)
def get_my_doctor_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.DOCTOR)),
):
    doctor = get_doctor_by_user_id(db, current_user.id)

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor profile not found",
        )

    return get_doctor_appointments(
        db=db,
        doctor_id=doctor.id,
    )

@router.patch(
    "/me/appointments/{appointment_id}/complete",
    response_model=AppointmentResponse,
)
def complete_my_doctor_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.DOCTOR)),
):
    doctor = get_doctor_by_user_id(db, current_user.id)

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor profile not found",
        )

    try:
        return complete_doctor_appointment(
            db=db,
            doctor_id=doctor.id,
            appointment_id=appointment_id,
        )

    except LookupError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.get(
    "/{doctor_id}",
    response_model=DoctorResponse,
)
def get_doctor_endpoint(
    doctor_id: int,
    db: Session = Depends(get_db),
):
    doctor = get_doctor_by_id(db, doctor_id)

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found",
        )

    return doctor


@router.put(
    "/{doctor_id}",
    response_model=DoctorResponse,
)
def update_doctor_endpoint(
    doctor_id: int,
    doctor_data: DoctorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    doctor, error = update_doctor(
        db,
        doctor_id,
        doctor_data,
    )

    if error == "doctor_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found",
        )

    if error == "clinic_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found",
        )

    if error == "specialization_not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Specialization not found",
        )

    return doctor


@router.delete(
    "/{doctor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_doctor_endpoint(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    deleted = delete_doctor(db, doctor_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found",
        )