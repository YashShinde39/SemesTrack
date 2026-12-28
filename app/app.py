# Business Logic

from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.schemas import MaterialRead, MaterialFeed, UserRead, UserCreate, UserUpdate
from app.db import Material, User, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select # allow us to select different materials
from app.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions  # type: ignore[import-untyped]
import shutil
import os
import uuid
import tempfile

from app.users import auth_backend, current_active_user, fastapi_users

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app=FastAPI(lifespan=lifespan) # automatically start the function whe the app is started

app.include_router(fastapi_users.get_auth_router(auth_backend), prefix='/auth/jwt', tags=['auth'])
# include all of the endpoints that fastapi-users provides for authentication (login, logout, reset password, etc.)
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix='/auth', tags=['auth'])
app.include_router(fastapi_users.get_reset_password_router(), prefix='/auth', tags=['auth'])
app.include_router(fastapi_users.get_verify_router(UserRead), prefix='/auth', tags=['auth'])
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate), prefix='/users', tags=['users'])

def get_file_type(content_type: str | None) -> str:
    kind = (content_type or '').split('/')[0]
    return kind if kind in ('image', 'video') else 'document' # pdf, doc, excel etc.

@app.post('/upload', response_model=MaterialRead)
async def upload_file(
    file: UploadFile = File(...), # to receive a file object to this endpoint
    session: AsyncSession = Depends(get_async_session), # dependency. injection,
    caption: str = Form(...),
    sub_name: str | None = Form(None),
    user: User = Depends(current_active_user), # only logged in users can upload
):
    temp_file_path=None
    filename = file.filename or "upload"

    try: #create a temp file that ends in whatever the file name is uploaded
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as temp_file:
            temp_file_path=temp_file.name
            shutil.copyfileobj(file.file, temp_file) # copy the content

        upload_result=imagekit.upload_file(
            file=open(temp_file_path, 'rb'), # rb- read bytes
            file_name=filename,
            options=UploadFileRequestOptions(
                use_unique_file_name=True,
                tags=['backend-upload']
            )
        )

        if upload_result.response_metadata.http_status_code==200:
            material=Material(
                user_id=user.id,
                caption=caption,
                url=upload_result.url,
                file_type=get_file_type(file.content_type),
                file_name=upload_result.name,
                sub_name=sub_name
            )

            session.add(material)
            await session.commit() # new data is written into the database
            await session.refresh(material) # look into the database and populate any entries
            # that were automatically created when it was added to the database (e.g. id, created_at)
            return material

        raise HTTPException(status_code=502, detail='File upload failed')
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()


@app.get('/feed', response_model=MaterialFeed) # endpoint to view different materials
async def get_feed(
    session: AsyncSession = Depends(get_async_session), # dependency injection
    user: User = Depends(current_active_user),
):
    result = await session.execute(select(Material).where(Material.user_id == user.id).order_by(Material.created_at.desc()))
    materials = [row[0] for row in result.all()] # fastapi returns a cursor object

    result=await session.execute(select(User))
    users=[row[0] for row in result.all()]
    user_dict={u.id: u.email for u in users}

    material_data=[]
    for material in materials: # create a more comprehensive object to return to frontend
        material_data.append(
            {
                'id':str(material.id),
                'sub_name': material.sub_name,
                'caption': material.caption,
                'url': material.url,
                'file_type': material.file_type,
                'file_name': material.file_name,
                'created_at': material.created_at.isoformat(),
                'is_owner': material.user_id==user.id,
                'email': user_dict.get(material.user_id, 'Unknown')
            }
        )

    return {'materials': material_data}


@app.delete('/delete/{material_id}')
async def delete_material(
    material_id: str,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):
    try:
        material_uuid=uuid.UUID(material_id)  # Convert the string to a UUID object
        # someone else's material is treated as not found
        result=await session.execute(select(Material).where(Material.id == material_uuid, Material.user_id == user.id))
        material=result.scalars().first() # get exact result rather than the object that contains the result

        if not material:
            raise HTTPException(status_code=404, detail='Material not found')

        await session.delete(material)
        await session.commit()

        return {'success': True, 'message': 'Material deleted successfully'}

    except HTTPException:
        raise # keep the 404 instead of turning it into a 500
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))