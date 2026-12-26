# Business Logic

from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.schemas import MaterialRead, MaterialFeed
from app.db import Material, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select # allow us to select different materials
from app.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions  # type: ignore[import-untyped]
import shutil
import os
import uuid
import tempfile

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app=FastAPI(lifespan=lifespan) # automatically start the function whe the app is started

@app.post('/upload', response_model=MaterialRead)
async def upload_file(
    file: UploadFile = File(...), # to receive a file object to this endpoint
    session: AsyncSession = Depends(get_async_session), # dependency. injection,
    caption: str = Form(...)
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
                caption=caption,
                url=upload_result.url,
                file_type='video' if file.content_type.startswith('video/') else 'image',
                file_name=upload_result.name
            )

            session.add(material)
            await session.commit() # new data is written into the database
            await session.refresh(material) # look into the database and populate any entries
            # that were automatically created when it was added to the database (e.g. id, created_at)
            return material
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()


@app.get('/feed', response_model=MaterialFeed) # endpoint to view different materials
async def get_feed(
    session: AsyncSession = Depends(get_async_session) # dependency injection
):
    result = await session.execute(select(Material).order_by(Material.created_at.desc()))
    materials = [row[0] for row in result.all()] # fastapi returns a cursor object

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
                'created_at': material.created_at.isoformat()
            }
        )

    return {'materials': material_data}


@app.delete('/delete/{material_id}')
async def delete_material(material_id: str, session: AsyncSession = Depends(get_async_session)):
    try:
        material_uuid=uuid.UUID(material_id)  # Convert the string to a UUID object
        result=await session.execute(select(Material).where(Material.id == material_uuid))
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