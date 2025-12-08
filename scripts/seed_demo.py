from datetime import datetime, timezone

from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.db.session import engine
from app.db.models import LeadORM, PropertyORM, UserORM
from app.models.auth import Role

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed():
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    with SessionLocal() as session:  # type: Session
        if session.scalar(select(UserORM).limit(1)):
            print("Seed skipped: users already exist")
            return

        buyer = UserORM(
            username="buyer1",
            full_name="Comprador Demo",
            role=Role.buyer,
            hashed_password=pwd_context.hash("buyer123"),
            disabled=False,
            created_at=datetime.now(timezone.utc),
        )
        admin = UserORM(
            username="admin1",
            full_name="Administrador Demo",
            role=Role.admin,
            hashed_password=pwd_context.hash("admin123"),
            disabled=False,
            created_at=datetime.now(timezone.utc),
        )

        property1 = PropertyORM(
            title="Piso céntrico luminoso",
            description="2 habitaciones, 1 baño, cerca del metro.",
            location="Madrid",
            price=320000,
        )
        property2 = PropertyORM(
            title="Chalet con jardín",
            description="4 habitaciones, 3 baños, piscina comunitaria.",
            location="Valencia",
            price=475000,
        )

        lead = LeadORM(
            buyer=buyer,
            property=property1,
            contact_info="comprador@example.com",
            status="contactado",
        )

        session.add_all([buyer, admin, property1, property2, lead])
        session.commit()
        print("Seed completed: demo users, properties y lead creado")


if __name__ == "__main__":
    seed()
