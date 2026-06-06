import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.core.config import settings
from app.core.logging import logger
from app.models.schemas import ProcessingResponse
from app.services.pipeline.resume_pipeline import resume_pipeline

router = APIRouter()

@router.post("/upload-resume", response_model=ProcessingResponse, status_code=status.HTTP_200_OK)
async def upload_resume(file: UploadFile = File(...)):
    """
    Uploads a resume (PDF/DOCX) and processes it to extract structured text.
    """
    upload_id = str(uuid.uuid4())
    logger.info(f"Received upload request for file: {file.filename}, ID: {upload_id}")

    # Validate extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        logger.warning(f"Invalid file extension: {ext}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
        )

    # Save temporarily
    temp_path = os.path.join(settings.UPLOAD_DIR, f"{upload_id}{ext}")
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Check size limit (naive approach after saving, or via middleware. For Phase 1, simple file size check after write)
        if os.path.getsize(temp_path) > settings.MAX_UPLOAD_SIZE:
            os.remove(temp_path)
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds the 10MB limit."
            )

        # Process file
        structured_data, quality = resume_pipeline.process(temp_path, file.filename)
        
        return ProcessingResponse(
            upload_id=upload_id,
            status="success",
            data=structured_data,
            quality=quality
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing file {upload_id}: {str(e)}")
        return ProcessingResponse(
            upload_id=upload_id,
            status="error",
            error=str(e)
        )
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
            logger.info(f"Cleaned up temporary file: {temp_path}")
