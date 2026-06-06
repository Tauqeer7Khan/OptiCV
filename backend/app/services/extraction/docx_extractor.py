import docx
from typing import Tuple
from app.services.extraction.base import BaseExtractor
from app.core.logging import logger

class DocxExtractor(BaseExtractor):
    def extract_text(self, file_path: str) -> Tuple[str, int]:
        """
        Extracts text from DOCX files, including tables and paragraphs.
        """
        try:
            doc = docx.Document(file_path)
            full_text = []

            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text.strip())

            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_data = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_data.append(cell.text.strip())
                    if row_data:
                        full_text.append(" | ".join(row_data))

            # DOCX doesn't have a direct page concept, we return 1 as a placeholder
            return "\n".join(full_text), 1
        except Exception as e:
            logger.error(f"Error extracting DOCX: {str(e)}")
            raise e
