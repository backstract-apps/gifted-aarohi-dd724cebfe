

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f3a1a5c158d2424ba7dbfba093689199-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzNzk1MzIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjMjdlLTdkMDEtN2Q0MS1hMTFlLTJjYWNkMWVjOGMyZiJdfSwicnciOnsibnMiOlsiMDE5ZWMyN2UtN2QwMS03ZDQxLWExMWUtMmNhY2QxZWM4YzJmIl19fSwicmlkIjoiNWQwOTdkZGItYTAxZC00MTdhLWEzZWQtNWE4MTdhM2E3NDI4In0.D7iffewBtjbnqSRmFwTISPXFzyNabISWFCOgB34hwMzUGp5H97ZQKb2CFROFBcFIX-GuEjZ5HxG2klTC1qVJBw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

