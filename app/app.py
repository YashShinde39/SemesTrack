# Business Logic

from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.schemas import SubjectRead, SubjectFeed
from app.db import Subject, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select # allow us to select different subjects
from app.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions
import shutil; import os; import uuid; import tempfile

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app=FastAPI(lifespan=lifespan) # automatically start the function whe the app is started

@app.post('/upload', response_model=SubjectRead)
async def upload_file(
    file: UploadFile = File(...), # to receive a file object to this endpoint
    session: AsyncSession = Depends(get_async_session), # dependency. injection,
    caption: str = Form(...)
):
    temp_file_path=None

    try: #create a temp file that ends in whatever the file name is uploaded
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path=temp_file.name
            shutil.copyfileobj(file.file, temp_file) # copy the content

        upload_result=imagekit.upload_file(
            file=open(temp_file_path, 'rb'), # rb- read bytes
            file_name=file.filename,
            options=UploadFileRequestOptions(
                use_unique_file_name=True,
                tags=['backend-upload']
            )
        )

        if upload_result.response_metadata.http_status_code==200:
            subject=Subject(
                caption=caption,
                url=upload_result.url,
                file_type='video' if file.content_type.startswith('video/') else 'image',
                file_name=upload_result.name
            )

            session.add(subject)
            await session.commit() # new data is written into the database
            await session.refresh(subject) # look into the database and populate any entries
            # that were automatically created when it was added to the database (e.g. id, created_at)
            return subject
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()


@app.get('/feed', response_model=SubjectFeed) # endpoint to view different subjects
async def get_feed(
    session: AsyncSession = Depends(get_async_session) # dependency injection
):
    result = await session.execute(select(Subject).order_by(Subject.created_at.desc()))
    subjects = [row[0] for row in result.all()] # fastapi returns a cursor object

    subject_data=[]

    for subject in subjects: # create a more comprehensive object to return to frontend
        subject_data.append(
            {
                'id':str(subject.id),
                'sub_name': subject.sub_name,
                'caption': subject.caption,
                'url': subject.url,
                'file_type': subject.file_type,
                'file_name': subject.file_name,
                'created_at': subject.created_at.isoformat()
            }
        )

    return {'subjects': subject_data}


@app.delete('/delete/{subject_id}', response_model=SubjectRead)
async def delete_subject(subject_id: str, session: AsyncSession = Depends(get_async_session)):
    try:
        subject_uuid=uuid.UUID(subject_id)  # Convert the string to a UUID object
        result=await session.execute(select(Subject).where(Subject.id == subject_uuid))
        subject=result.scalars().first() # get exact result rather than the object that contains the result

        if not subject:
            raise HTTPException(status_code=404, detail='Subject not found')

        await session.delete(subject)
        await session.commit()

        return {'success': True, 'message': 'Subject deleted successfully'}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))