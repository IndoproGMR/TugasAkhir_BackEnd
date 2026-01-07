from APP.config.manager.sqlmanager import Base
from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    Text,
)
from sqlalchemy.sql import func


class SurvaiRaw(Base):
    __tablename__ = "dataSurai"

    id = Column(Integer, primary_key=True, autoincrement=True)

    visitorID = Column(Text, nullable=True)

    produk_link = Column(Text, nullable=True)

    dataSurai = Column(Text, nullable=True, default="{}")


class WDMSurvai(Base):
    __tablename__ = "WDMSurvai"

    id = Column(Integer, primary_key=True, autoincrement=True)

    dataSurvai = Column(Text, nullable=True, default="{}")
    lastVersion = Column(Text, nullable=True, default="{}")

    req_create = Column(DateTime, server_default=func.now())
    req_update = Column(DateTime, onupdate=func.now())
