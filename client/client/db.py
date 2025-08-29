from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import DB_PATH

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()

class WeatherObservation(Base):
    __tablename__ = "weather_observations"
    id = Column(Integer, primary_key=True)
    ts = Column(DateTime, index=True)     # naive UTC
    source = Column(String(32), default="open-meteo")
    lat = Column(Float)
    lon = Column(Float)
    metric = Column(String(64))           # e.g., temperature_2m
    value = Column(Float)
    unit = Column(String(32))
    __table_args__ = (UniqueConstraint("ts","lat","lon","metric", name="uix_weather_row"),)

class Article(Base):
    __tablename__ = "articles"
    id = Column(Integer, primary_key=True)
    source = Column(String(128))
    title = Column(Text)
    url = Column(Text)
    published_at = Column(DateTime, index=True)
    summary_raw = Column(Text)
    summary_ai = Column(Text)
    tags = Column(Text)
    __table_args__ = (UniqueConstraint("source","url", name="uix_article_src_url"),)

def init_db():
    Base.metadata.create_all(bind=engine)
