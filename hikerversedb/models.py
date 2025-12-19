import math
import uuid
from datetime import datetime

from pydantic import EmailStr
from sqlalchemy import select, ForeignKey, Text, String, and_, update, DECIMAL, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, Session

from hikerversedb.database import Base
from hikerversedb.hash import verify_password


SC_PRECISION = 20
SC_SCALE = 3


class Commander(Base):
    __tablename__ = "commanders"
    id: Mapped[str] = mapped_column(String(50),
                                    primary_key=True, index=True, default=str(uuid.uuid4())
                                    )

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(default=False)
    is_logged_in: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        server_default=text('CURRENT_TIMESTAMP'),
        server_onupdate=text('CURRENT_TIMESTAMP'),
    )

    commands: Mapped[list["Command"]] = relationship(back_populates="commander")
    spacecraft: Mapped[list["Spacecraft"]] = relationship(back_populates="commander")

    @classmethod
    def find_by_email(cls, db: Session, email: EmailStr):
        query = select(cls).where(cls.email == email)
        result = db.execute(query)
        return result.scalars().first()

    @classmethod
    def authenticate(cls, db: Session, email: str, password: str):
        user = cls.find_by_email(db=db, email=email)
        if not user or not verify_password(password, user.password):
            return False
        return user


class BlackListToken(Base):
    __tablename__ = "blacklisttokens"
    id: Mapped[str] = mapped_column(String(50),
                                    primary_key=True, index=True, default=str(uuid.uuid4())
                                    )
    expire: Mapped[datetime]
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)


class Command(Base):
    __tablename__ = "commands"
    id: Mapped[str] = mapped_column(String(50),
                                    primary_key=True, index=True, default=str(uuid.uuid4())
                                    )
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    execute_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    tag: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)

    commander_id: Mapped[str] = mapped_column(String(50),
                                              ForeignKey("commanders.id",
                                                         ondelete="CASCADE")
                                              )
    commander: Mapped["Commander"] = relationship(back_populates="commands")

    @classmethod
    def find_by_commander(cls, db: Session, commander: Commander):
        query = select(cls).where(cls.commander_id == commander.id)
        result = db.execute(query)
        return result.scalars().all()

class Spacecraft(Base):
    __tablename__ = "spacecraft"
    id: Mapped[str] = mapped_column(String(50),
                                    primary_key=True, index=True, default=str(uuid.uuid4())
                                    )
    spacecraft_name: Mapped[str] = mapped_column(String(255), default="SC Cataphract")
    spacecraft_metadata: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )
    position_x: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    position_y: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    position_z: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)

    velocity_x: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    velocity_y: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    velocity_z: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)

    accel_x: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    accel_y: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    accel_z: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)

    attitude_x: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    attitude_y: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)
    attitude_z: Mapped[float] = mapped_column(DECIMAL(precision=SC_PRECISION, scale=SC_SCALE), default=0.0)

    commander_id: Mapped[str] = mapped_column(String(50),
                                              ForeignKey("commanders.id",
                                                         ondelete="CASCADE")
                                              )
    commander: Mapped["Commander"] = relationship(back_populates="spacecraft")

    @classmethod
    def find_by_ident(cls, db, sc_ident, commander_id):
        query = select(cls).where(and_(cls.id == sc_ident, cls.commander_id == commander_id))
        result = db.execute(query)
        return result.scalars().first()

    @classmethod
    def find_by_commander(cls, db, commander_id):
        query = select(cls).where(cls.commander_id == commander_id)
        result = db.execute(query)
        return result.scalars().all()

    @classmethod
    def update_position_velocity(cls, db, sc_ident, position, velocity):
        query = (
            update(cls)
            .where(cls.id == sc_ident)
            .values(
                position_x=position[0],
                position_y=position[1],
                position_z=position[2],
                velocity_x=velocity[0],
                velocity_y=velocity[1],
                velocity_z=velocity[2],
                updated_at=datetime.utcnow()
            )
        )
        db.execute(query)
        db.commit()

    @classmethod
    def get_speed(cls):
        return math.sqrt(math.pow(cls.velocity_x, 2) +
                         math.pow(cls.velocity_y, 2) +
                         math.pow(cls.velocity_z, 2))
