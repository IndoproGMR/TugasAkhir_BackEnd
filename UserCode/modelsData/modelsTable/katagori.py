from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Double,
    Integer,
    SmallInteger,
    String,
    Text,
)

from sqlalchemy.sql import func

from APP.config.manager.sqlmanager import Base


class katagoriReview(Base):
    __tablename__ = "katagori_review"

    id = Column(Integer, primary_key=True, autoincrement=True)

    katagoriReview = Column(Text)

    jsonSave = Column(Text, nullable=True)
    jsonCompiled = Column(Text, nullable=True)
    katagoriCode = Column(Text, index=True)
    bobot = Column(Integer, default=1)
    diskripsi = Column(Text, nullable=True)

    create = Column(DateTime, server_default=func.now())
    update = Column(DateTime, onupdate=func.now())
