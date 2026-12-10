from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Clinic(Base):
    __tablename__ = "clinics"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(255))
    address: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str] = mapped_column(String(20))

    # Все администраторы этой клиники
    admin_profiles = relationship(
        "AdminProfile",
        back_populates="clinic",
    )

    # Заявки, связанные с этой клиникой
    admin_applications = relationship(
        "AdminApplication",
        back_populates="clinic",
    )