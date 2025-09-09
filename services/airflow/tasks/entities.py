from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import  Column, Integer, String, SmallInteger, \
    Text, BigInteger, Boolean, Date, DateTime, ForeignKey, Float

Base = declarative_base()


class Security_Type(Base):
    __tablename__ = "Security_Types"
    id = Column(SmallInteger, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String, nullable=False)
    securities = relationship("Security", back_populates="security_type")


class Security(Base):
    __tablename__ = "Securities"
    id = Column(Integer, primary_key=True)
    secid = Column(String, nullable=False, unique=True)
    shortname = Column(String, nullable=False, unique=True)
    regnumber = Column(String, unique=True)
    name = Column(String, nullable=False, unique=True)
    security_type_id = Column(SmallInteger, ForeignKey("Security_Types.id"), nullable=False)
    isin = Column(String, unique=True)
    is_traded = Column(Boolean, nullable=False)
    emitent_id = Column(SmallInteger)
    emitent_title = Column(String)
    emitent_inn = Column(BigInteger)
    emitent_okpo = Column(BigInteger)
    type = Column(String, nullable=False)
    group = Column(String, nullable=False)
    primary_board_id = Column(String, nullable=False)
    marketprice_board_id = Column(String)
    security_type = relationship("Security_Type", back_populates="securities")
    daily_quotes = relationship("Daily_Quote", back_populates="security")


class Daily_Quote(Base):
    __tablename__ = "Daily_Quotes"
    id = Column(BigInteger, primary_key=True)
    board_id = Column(String, nullable=False)
    trade_date = Column(Date, nullable=False)
    security_id = Column(Integer, ForeignKey("Securities.id"), nullable=False)
    num_trades = Column(Integer, nullable=False)
    value = Column(Float, nullable=False)
    open = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    legal_close_price = Column(Float, nullable=False)
    wa_price = Column(Float, nullable=False)
    volume = Column(BigInteger, nullable=False)
    currency_id = Column(String, nullable=False)
    admitted_quote = Column(Float)
    security = relationship("Security", back_populates="daily_quotes")
    stock_daily_metrics = relationship("Stock_Daily_Metric", back_populates="daily_quote")
    bond_daily_metrics = relationship("Bond_Daily_Metric", back_populates="daily_quote")


class Stock_Daily_Metric(Base):
    __tablename__ = "Stock_Daily_Metrics"
    daily_quote_id = Column(BigInteger, ForeignKey("Daily_Quotes.id"), primary_key=True)
    trend_cls_pr = Column(Float, nullable=False)
    daily_quote = relationship("Daily_Quote", back_populates="stock_daily_metrics")


class Bond_Daily_Metric(Base):
    __tablename__ = "Bond_Daily_Metrics"
    daily_quote_id = Column(BigInteger, ForeignKey("Daily_Quotes.id"), primary_key=True)
    accint = Column(Float, nullable=False)
    yield_close = Column(Float, nullable=False)
    duration = Column(SmallInteger, nullable=False)
    bei_close = Column(Float)
    iri_cpi_close = Column(Float)
    mat_date = Column(Date, nullable=False)
    daily_quote = relationship("Daily_Quote", back_populates="bond_daily_metrics")