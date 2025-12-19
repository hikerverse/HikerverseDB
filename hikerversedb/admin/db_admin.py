from sqlalchemy import create_engine

from hikerversedb import config
from hikerversedb.database import Base
from hikerversedb.models import Commander, BlackListToken, Command

DB_URL = f"mysql+pymysql://{config.POSTGRES_USER}:{config.POSTGRES_PASSWORD}@{config.POSTGRES_HOST}:{config.POSTGRES_PORT}/{config.POSTGRES_DB}"

engine = create_engine(str(DB_URL), future=True, echo=True)

Base.metadata.drop_all(engine, checkfirst=True)
Base.metadata.create_all(engine)


