from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Bạn thay username và password của bạn vào đây nhé
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:password@localhost/hospital_db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()