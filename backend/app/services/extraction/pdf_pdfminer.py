from pdfminer.high_level import extract_text
from typing import Tuple
from app.services.extraction.base import BaseExtractor
from app.core.logging import logger

class PDFMinerExtractor(BaseExtractor):
    def extract_text(self, file_path: str) -> Tuple[str, int]:
        """
        Fallback extraction using pdfminer.six.
        """
        try:
            # pdfminer doesn't return page count easily with just extract_text, 
            # but we can get it by parsing or assume 0 if it's a fallback.
            text = extract_text(file_path)
            # Estimate pages roughly or return 0 for fallback
            pages = text.count('\x0c') + 1 
            return text, pages
        except Exception as e:
            logger.error(f"Error extracting PDF with pdfminer: {str(e)}")
            raise e
