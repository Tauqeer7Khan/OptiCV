import os
from typing import Dict, Any, Tuple
from app.core.logging import logger
from app.models.schemas import StructuredResume, ExtractionQuality, ResumeMetadata, ContactInfo
from app.services.extraction.pdf_pymupdf import PyMuPDFExtractor
from app.services.extraction.pdf_pdfminer import PDFMinerExtractor
from app.services.extraction.docx_extractor import DocxExtractor
from app.services.processing.cleaner import TextCleaner
from app.services.processing.normalizer import normalizer
from app.services.processing.section_detector import section_detector

class ResumePipeline:
    def __init__(self):
        self.pymupdf_extractor = PyMuPDFExtractor()
        self.pdfminer_extractor = PDFMinerExtractor()
        self.docx_extractor = DocxExtractor()
        self.cleaner = TextCleaner()

    def process(self, file_path: str, filename: str) -> Tuple[StructuredResume, ExtractionQuality]:
        """
        End-to-end pipeline for processing a resume file.
        """
        logger.info(f"Starting pipeline for {filename}")
        warnings = []
        ext = os.path.splitext(filename)[1].lower()
        
        # 1. Extraction
        text, pages = "", 0
        try:
            if ext == ".pdf":
                try:
                    text, pages = self.pymupdf_extractor.extract_text(file_path)
                except Exception as e:
                    logger.warning(f"PyMuPDF failed, trying PDFMiner: {str(e)}")
                    warnings.append("Primary PDF extraction failed. Used fallback.")
                    text, pages = self.pdfminer_extractor.extract_text(file_path)
            elif ext == ".docx":
                text, pages = self.docx_extractor.extract_text(file_path)
            else:
                raise ValueError(f"Unsupported file format: {ext}")
        except Exception as e:
            logger.error(f"Extraction failed: {str(e)}")
            raise ValueError(f"Failed to extract text from {filename}: {str(e)}")

        if not text.strip():
            raise ValueError("Extracted text is empty.")

        # 2. Cleaning
        cleaned_text = self.cleaner.clean(text)
        
        # 3. Normalization (Optional context layer, mostly for search/ATS, 
        # but we keep cleaned_text for section detection to preserve formatting like newlines)
        # normalized_text = normalizer.normalize(cleaned_text)
        
        # 4. Section Detection
        sections = section_detector.detect_sections(cleaned_text)
        
        # 5. JSON Generation
        contact_dict = sections.get("contact", {})
        contact_info = ContactInfo(
            name=contact_dict.get("name", ""),
            email=contact_dict.get("email", ""),
            phone=contact_dict.get("phone", ""),
            linkedin=contact_dict.get("linkedin", ""),
            github=contact_dict.get("github", "")
        )

        metadata = ResumeMetadata(file_name=filename, pages=pages)
        
        # Calculate naive quality score
        quality_score = 100.0
        if not sections["experience"]:
            quality_score -= 20
            warnings.append("No experience section detected.")
        if not sections["education"]:
            quality_score -= 20
            warnings.append("No education section detected.")
        if not contact_info.email and not contact_info.phone:
            quality_score -= 10
            warnings.append("No contact information detected.")

        quality = ExtractionQuality(
            quality_score=max(0.0, quality_score),
            warnings=warnings
        )
        
        # Format experience/education into dicts
        structured_data = StructuredResume(
            metadata=metadata,
            contact_info=contact_info,
            summary=sections.get("summary", ""),
            skills=sections.get("skills", []),
            experience=[{"raw_text": exp} for exp in sections.get("experience", [])],
            education=[{"raw_text": edu} for edu in sections.get("education", [])],
            projects=[{"raw_text": proj} for proj in sections.get("projects", [])],
            certifications=sections.get("certifications", []),
            languages=sections.get("languages", [])
        )

        return structured_data, quality

resume_pipeline = ResumePipeline()
