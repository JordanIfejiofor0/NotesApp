from collections.abc import AsyncGenerator
import uuid #generate a unique identifer

from sqlalchemy import Column,String,Text,DateTime,ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession,create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base,relationship
from sqlalchemy.orm import DeclarativeBase,relationship
from datetime import datetime
from fastapi_users.db import SQLAlchemyUserDatabase,SQLAlchemyBaseUserTableUUID
from fastapi import Depends, Request
DATABASE_URL = "sqlite+aiosqlite:///.test.db"

class Base(DeclarativeBase):
    pass

class User(SQLAlchemyBaseUserTableUUID,Base):
    #A user can have many notes
    notes = relationship("Note",back_populates="user")

class Note(Base):
    __tablename__ = "notes"

    #Requirments to make a note#
    id = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    caption = Column(Text)
    content = Column(Text)
    created_at = Column(DateTime,default=datetime.utcnow)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"))

    user = relationship("User",back_populates="notes")


engine = create_async_engine(DATABASE_URL)
async_sessionmaker = async_sessionmaker(engine,expire_on_commit=False)



async def create_db_and_tables():
    async with engine.begin() as conn:
        #Finds everthing that inherits from DeclarativeBase and puts them inside the data base
        await conn.run_sync(Base.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession,None]:
    async with async_sessionmaker() as session:
        yield session

async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session,User)

