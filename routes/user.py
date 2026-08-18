from fastapi import APIRouter
from config.db import conn
from models.user import users
from schemas.index import User

user = APIRouter()

def serialize(rows):
    return [dict(row._mapping) for row in rows]

@user.get("/")
async def get_users():
    return serialize(conn.execute(users.select()).fetchall())


@user.get("/{id}")
async def get_user(id: int):
    return serialize(conn.execute(users.select().where(users.c.id == id)).fetchall())


@user.post("/")
async def write_data(user_data: User):
    conn.execute(users.insert().values(
        name=user_data.name,
        email=user_data.email,
        password=user_data.password
    ))
    conn.commit()

    return serialize(conn.execute(users.select()).fetchall())


@user.put("/{id}")
async def update_data(id: int, user_data: User):
    conn.execute(users.update().values(
        name=user_data.name,
        email=user_data.email,
        password=user_data.password
    ).where(users.c.id == id))
    conn.commit()

    return serialize(conn.execute(users.select()).fetchall())


@user.delete("/{id}")
async def delete_data(id: int):
    conn.execute(users.delete().where(users.c.id == id))
    conn.commit()

    return serialize(conn.execute(users.select()).fetchall())