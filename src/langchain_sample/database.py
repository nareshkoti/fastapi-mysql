from os import getenv

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

# 1. Create the engine and pool ONCE when the app starts
engine = create_engine(
    url=str(getenv("DATABASE_URL")),
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
    pool_pre_ping=True,
    echo=True,
)

# 2. SessionLocal is a factory (created once)
SessionLocal = sessionmaker(
    autoflush=False,
    bind=engine,
    autocommit=False,
    expire_on_commit=False,
)


# 3. Borrow a single session from the pool per request
def get_db():
    db = SessionLocal()  # <-- Instantiate with () to get a Session
    try:
        yield db
    finally:
        db.close()  # <-- Works now because 'db' is a Session, not sessionmaker
