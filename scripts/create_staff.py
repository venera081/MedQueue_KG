from getpass import getpass

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.enums import UserRole
from app.models.user import User
from app.services.user_manager import get_user_by_email


def create_staff():
    print("=== Create Verification Staff Account ===")

    email = input("Email: ").strip().lower()
    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    phone = input("Phone: ").strip()

    password = getpass("Password: ")
    confirm_password = getpass("Confirm password: ")

    if not all([email, first_name, last_name, phone]):
        print("Error: All fields are required.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return

    db = SessionLocal()

    try:
        existing_user = get_user_by_email(db, email)

        if existing_user:
            print("Error: User with this email already exists.")
            return

        staff = User(
            email=email,
            hashed_password=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            role=UserRole.VERIFICATION_STAFF,
        )

        db.add(staff)
        db.commit()

        print("\nVerification staff account created successfully.")
        print(f"Email: {staff.email}")
        print(f"Role: {staff.role.value}")

    except Exception:
        db.rollback()
        print("Error: Could not create staff account.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_staff()