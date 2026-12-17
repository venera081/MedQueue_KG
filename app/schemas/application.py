from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import ApplicationStatus


class AdminApplicationCreate(BaseModel):
    clinic_id: int | None = None
    clinic_name: str | None = Field(default=None, max_length=255)
    clinic_address: str | None = Field(default=None, max_length=255)
    clinic_phone: str | None = Field(default=None, max_length=20)

    @model_validator(mode="after")
    def validate_clinic_data(self):
        if self.clinic_id is not None:
            if any([
                self.clinic_name,
                self.clinic_address,
                self.clinic_phone,
            ]):
                raise ValueError(
                    "Provide either clinic_id or new clinic details"
                )
        else:
            if not self.clinic_name or not self.clinic_address:
                raise ValueError(
                    "Clinic name and address are required"
                )

        return self


class AdminApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    clinic_id: int | None
    clinic_name: str
    clinic_address: str
    clinic_phone: str | None
    status: ApplicationStatus
    reviewed_by: int | None
    reviewed_at: datetime | None
    rejection_reason: str | None
    created_at: datetime


class AdminApplicationReview(BaseModel):
    status: ApplicationStatus
    rejection_reason: str | None = Field(default=None, max_length=1000)
