

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-d43dbdf5b20740539930613e7af6623f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzQ0MjYyOTUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWQyNDBjLTc2MDEtN2Q2MC04NDRkLWM5NDEwMTc2MWE5YSJdfSwicnciOnsibnMiOlsiMDE5ZDI0MGMtNzYwMS03ZDYwLTg0NGQtYzk0MTAxNzYxYTlhIl19fSwicmlkIjoiMmVjZGJmOWQtOGJkZi00ODdkLTlmZWQtMTRmYWQ3MTM0NDY1In0.WMMOpb26PzOh-Jhib2ku0xufpdXynQrARYdxi7nBAFmB5fJfhzKNfDtm1HaCCv33O5zlpgoJta640k-eaCmkDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

