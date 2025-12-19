from typing import Optional

from sqlalchemy import select, and_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from hikerservespacecraft.utils.serialization import deserialize2
from hikerversedb import models


def find_commander(db: Session, commander_id: str) -> Optional[models.Commander]:
    if not commander_id:
        raise ValueError("Commander ID must be a non-empty string.")

    try:
        query = select(models.Commander).where(models.Commander.id == commander_id)
        result = db.execute(query)
        commander = result.scalars().first()

        if not commander:
            raise LookupError(f"No commander found with ID: {commander_id}")

        return commander
    except SQLAlchemyError as e:
        # Log the exception (optional)
        print(f"Database error occurred: {e}")
        raise


def find_spacecraft_db_model(db: Session, sc_ident: str, commander_id: str) -> Optional[models.Spacecraft]:
    if not commander_id:
        raise ValueError("Commander ID must be a non-empty string.")

    if not sc_ident:
        raise ValueError("Spacecraft ID must be a non-empty string.")

    try:
        query = (select(models.Spacecraft)
                 .where(and_(models.Spacecraft.id == sc_ident, models.Spacecraft.commander_id == commander_id)))
        result = db.execute(query)
        spacecraft = result.scalars().first()

        if not spacecraft:
            raise LookupError(f"No spacecraft found with ID: {sc_ident}")

        return spacecraft
    except SQLAlchemyError as e:
        # Log the exception (optional)
        print(f"Database error occurred: {e}")
        raise


def find_spacecraft(db: Session, sc_ident: str, commander_id: str) -> Optional[models.Spacecraft]:
    sc_db_ = find_spacecraft_db_model(db=db, sc_ident=sc_ident, commander_id=commander_id)
    return deserialize2(sc_db_.spacecraft_metadata, format="json") if sc_db_ else None


def find_all_active_spacecraft(db: Session) -> list[models.Spacecraft]:
    try:
        query = (select(models.Spacecraft)
                 .where(models.Spacecraft.is_active == True))
        result = db.execute(query)
        spacecraft_list = result.scalars().all()

        return list(spacecraft_list)
    except SQLAlchemyError as e:
        # Log the exception (optional)
        print(f"Database error occurred: {e}")
        raise

def find_all_spacecraft(db: Session) -> list[models.Spacecraft]:
    try:
        query = (select(models.Spacecraft))
        result = db.execute(query)
        spacecraft_list = result.scalars().all()

        return list(spacecraft_list)
    except SQLAlchemyError as e:
        # Log the exception (optional)
        print(f"Database error occurred: {e}")
        raise
