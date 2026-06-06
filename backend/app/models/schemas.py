from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ContactInfo(BaseModel):
    name: str = ""
    email: Optional[str] = ""
    phone: Optional[str] = ""
    linkedin: Optional[str] = ""
    github: Optional[str] = ""

class ResumeMetadata(BaseModel):
    file_name: str
    pages: int
    upload_date: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

class ExtractionQuality(BaseModel):
    quality_score: float
    warnings: List[str] = []

class StructuredResume(BaseModel):
    metadata: ResumeMetadata
    contact_info: ContactInfo = Field(default_factory=ContactInfo)
    summary: str = ""
    skills: List[str] = []
    experience: List[Dict[str, Any]] = []
    education: List[Dict[str, Any]] = []
    projects: List[Dict[str, Any]] = []
    certifications: List[str] = []
    languages: List[str] = []

class ProcessingResponse(BaseModel):
    upload_id: str
    status: str
    data: Optional[StructuredResume] = None
    quality: Optional[ExtractionQuality] = None
    error: Optional[str] = None
