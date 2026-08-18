from fastapi import FastAPI
from routes.index import user
from config.db import engine, meta

app = FastAPI()

meta.create_all(engine)

app.include_router(user)