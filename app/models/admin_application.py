from datetime import datetime, timezone

from sqlalchemy import (
    ForeignKey,
    String,
    DateTime,
    Enum as SQLAlchemyEnum,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import ApplicationStatus


class AdminApplication(Base):
    __tablename__ = "admin_applications"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Пользователь, подавший заявку
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    # Существующая клиника, если заявка подана для неё
    clinic_id: Mapped[int | None] = mapped_column(
        ForeignKey("clinics.id"),
        nullable=True,
    )

    # Данные новой клиники, если она ещё не зарегистрирована
    clinic_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    clinic_address: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    clinic_phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    status: Mapped[ApplicationStatus] = mapped_column(
        SQLAlchemyEnum(ApplicationStatus),
        default=ApplicationStatus.PENDING,
        nullable=False,
    )

    # Сотрудник MedQueue KG, рассмотревший заявку
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    rejection_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    applicant = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="admin_applications",
    )

    reviewer = relationship(
        "User",
        foreign_keys=[reviewed_by],
        back_populates="reviewed_admin_applications",
    )

    clinic = relationship(
        "Clinic",
        back_populates="admin_applications",
    )
