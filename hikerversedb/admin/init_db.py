# python
import json
import uuid
import datetime

from sqlalchemy import text

from hikerservespacecraft.spacecraft_constructor import get_initial_spacecraft
from hikerservespacecraft.utils.serialization import serialize
from hikerverseapiserver.core.hash import get_password_hash
from hikerverseapiserver.dependencies import get_db
from hikerversedb import models


def populate_with_sa():
    from sqlalchemy import Table, Column, String, Boolean, DateTime, MetaData, insert

    metadata = MetaData()
    commanders = Table(
        "commanders",
        metadata,
        Column("id", String, primary_key=True),
        Column("email", String),
        Column("full_name", String),
        Column("password", String),
        Column("is_active", Boolean),
        Column("is_logged_in", Boolean),
        Column("created_at", DateTime),
    )

    db_gen = get_db()
    db = next(db_gen)

    user_id = str(uuid.uuid4())

    try:
        data_row = {
            "id": user_id,
            "email": f"{user_id}@sss.com",
            "full_name": "Simon Pegg",
            "password": get_password_hash("password"),
            "is_active": True,
            "is_logged_in": True,
            "created_at": datetime.datetime.utcnow()
        }
        stmt = insert(commanders).values(**data_row)
        db.execute(stmt)
        db.commit()

        _default_spacecraft = get_initial_spacecraft()
        default_initial_spacecraft_dict = serialize(_default_spacecraft)
        default_initial_spacecraft_json = json.dumps(default_initial_spacecraft_dict)

        default_initial_spacecraft = models.Spacecraft(commander_id=user_id,
                                                       spacecraft_metadata=default_initial_spacecraft_json)
        default_initial_spacecraft.id = str(uuid.uuid4())

        # add this spacecraft to the commander
        commander = db.get(models.Commander, user_id)
        commander.spacecraft.append(default_initial_spacecraft)
        db.commit()

    finally:
        try:
            db_gen.close()
        except Exception:
            try:
                db.close()
            except Exception:
                pass


if __name__ == '__main__':
    populate_with_sa()
