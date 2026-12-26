from collections.abc import AsyncGenerator
import uuid # to generate random unique id

from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from fastapi import Depends
from fastapi_users.db import SQLAlchemyUserDatabase, SQLAlchemyBaseUserTableUUID
from fastapi_users_db_sqlalchemy.generics import GUID # same id type that fastapi-users uses for users
from datetime import datetime
from fastapi_users.db import SQLAlchemyUserDatabase, SQLAlchemyBaseUserTableUUID

DATABASE_URL='sqlite+aiosqlite:///./test.db' # connect to local database file on our own computer for development 
# and other url for production

class Base(DeclarativeBase):
    pass

class User(SQLAlchemyBaseUserTableUUID, Base): # table name is 'user'; has id, email, hashed_password etc.
    __tablename__='user'
    materials=relationship('Material', back_populates='user') # one user has many materials



class Material(Base):
    __tablename__='material'

    id=Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id=Column(GUID, ForeignKey('user.id'), nullable=False) # references the user table
    sub_name=Column(Text, unique=True)
    caption=Column(Text, nullable=False)
    url=Column(String, unique=True, nullable=False)
    file_type=Column(String, nullable=False)
    file_name=Column(String, nullable=False)
    created_at=Column(DateTime, default=datetime.utcnow)
    
    user=relationship('User', back_populates='materials') # autommatically links objects together
    # and allow us to use .material (on user) and .user (on material) attributes

    # one-to-many relationship


engine=create_async_engine(DATABASE_URL) # actually create database
async_session_maker=async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all) # find all the classes that inherit from the DeclarativeBase

async def get_async_session() -> AsyncGenerator[AsyncSession, None]: # allow us to access the database
    async with async_session_maker() as session:
        yield session

async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)