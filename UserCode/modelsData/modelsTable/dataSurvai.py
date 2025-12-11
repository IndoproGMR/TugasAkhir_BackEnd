from APP.config.manager.sqlmanager import Base
from sqlalchemy import Column, Integer, Text


class SurvaiRaw(Base):
    __tablename__ = "dataSurai"

    id = Column(Integer, primary_key=True, autoincrement=True)

    visitorID = Column(Text, nullable=True)

    produk_link = Column(Text, nullable=True)

    dataSurai = Column(Text, nullable=True, default="{}")
