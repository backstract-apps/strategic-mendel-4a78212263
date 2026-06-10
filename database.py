

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-17bc478f538d4caca5a9819744e4a5ae-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwOTA5OTMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViMTRiLWI5MDEtNzM1NC04NzJjLWFmMjNiNzE2N2E1OSJdfSwicnciOnsibnMiOlsiMDE5ZWIxNGItYjkwMS03MzU0LTg3MmMtYWYyM2I3MTY3YTU5Il19fSwicmlkIjoiM2JhMWIzNmQtOGQwOC00NjM2LThiNzEtYzc5MmU5MTBmNDk4In0.bgEAPL9ajmDiNqoVCruVBAHzRy-Lbf1GUbQv-iBjUNy9KFLg6-H6s9xPJeHc8fwhVamMN9NST50p3kSk8fYrAw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

