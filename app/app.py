from fastapi import FastAPI,HTTPException,UploadFile,Form,Depends
from app.schemas import NoteCreate,UserCreate,UserRead,UserUpdate


from sqlalchemy import select
from app.db import Note,create_db_and_tables,get_async_session,User
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

import shutil
import os
import uuid
import tempfile

from app.users import auth_backend,current_active_user,fastapi_users

@asynccontextmanager
async def lifespan(app:FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
#In my app we want to include all of the endpoints that are provided by  fast api users
app.include_router(fastapi_users.get_auth_router(auth_backend),prefix="/auth/jwt",tags=["auth"])
#From schemas
app.include_router(fastapi_users.get_register_router(UserRead,UserCreate),prefix="/auth",tags=["auth"])
app.include_router(fastapi_users.get_verify_router(UserRead),prefix="/auth",tags=["auth"])
app.include_router(fastapi_users.get_users_router(UserRead,UserUpdate),prefix="/users",tags=["users"])



@app.post("/create_note")
async def upload_note(
    caption: str = Form(""),
    content: str = Form(""),
    user:User = Depends(current_active_user),
    session:AsyncSession = Depends(get_async_session)
):
    note = Note(
        caption=caption,
        content=content,
        user_id=user.id
    )
    session.add(note)
    await session.commit()
    await session.refresh(note)
    return note

@app.get("/notes")
async def get_feed(
    session: AsyncSession = Depends(get_async_session),
    user:User = Depends(current_active_user),
):
    result = await session.execute(
    select(Note)
    .where(Note.user_id == user.id)
    .order_by(Note.created_at.desc())
    )
    notes = [row[0] for row in result.all()]

    result = await session.execute(select(User))
    users = [row[0] for row in result.all()]
    user_dict = {u.id: u.email for u in users}


    notes_data = []
    for note in notes:
        notes_data.append(
            {
                "id":str(note.id),
                "caption":note.caption,
                "content":note.content,
                "created_at":note.created_at.isoformat(),
                "is_owner": note.user_id == user.id,
                "email": user_dict.get(note.user_id)
            }
        )

    return {"notes":notes_data}

@app.delete("/notes/{note_id}")
async def delete_note(
    note_id:str,
    session: AsyncSession = Depends(get_async_session)
):
    try:
        note_uuid = uuid.UUID(note_id)

        result = await session.execute(select(Note).where(Note.id == note_uuid))
        note = result.scalars().first()

        if not note:
            raise HTTPException(status_code=404,detail="Post not found")

        await session.delete(note)
        await session.commit()

        return {"success":True,"message":"Note succesfully deleted"}
    
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))




    