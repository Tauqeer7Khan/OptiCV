import fitz  # PyMuPDF
from typing import Tuple, List, Dict
from app.services.extraction.base import BaseExtractor
from app.core.logging import logger

class PyMuPDFExtractor(BaseExtractor):
    def extract_text(self, file_path: str) -> Tuple[str, int]:
        """
        Extracts text from PDF, handling multi-column layouts using block sorting.
        """
        try:
            doc = fitz.open(file_path)
            num_pages = len(doc)
            full_text = []

            for page_num in range(num_pages):
                page = doc[page_num]
                
                # Extract dictionary of text blocks
                # blocks = page.get_text("dict")["blocks"]
                # A simpler approach that handles multi-column well in PyMuPDF is sort=True
                # But to explicitly control block sorting, we can extract raw blocks
                blocks = page.get_text("blocks")
                
                # Each block in PyMuPDF is (x0, y0, x1, y1, "text", block_no, block_type)
                # block_type == 0 means text
                text_blocks = [b for b in blocks if b[6] == 0]
                
                # Sort blocks top-to-bottom, left-to-right
                # We can cluster by 'y0' coordinate (with some tolerance) and then sort by 'x0'
                # Alternatively, sorting by x0 first for columns, then y0
                
                # Simple heuristic for reading order: group into columns
                page_width = page.rect.width
                left_col = []
                right_col = []
                full_width = []
                
                for b in text_blocks:
                    x0, y0, x1, y1, text, _, _ = b
                    width = x1 - x0
                    
                    if width > page_width * 0.7:
                        # Full width block
                        full_width.append((y0, text))
                    elif x0 > page_width / 2:
                        # Right column
                        right_col.append((y0, text))
                    else:
                        # Left column
                        left_col.append((y0, text))
                        
                # Sort each section by vertical position
                full_width.sort(key=lambda x: x[0])
                left_col.sort(key=lambda x: x[0])
                right_col.sort(key=lambda x: x[0])
                
                # Reconstruct: Typically full width at top, then left col, then right col
                page_text_parts = []
                for _, text in full_width:
                    page_text_parts.append(text.strip())
                for _, text in left_col:
                    page_text_parts.append(text.strip())
                for _, text in right_col:
                    page_text_parts.append(text.strip())
                    
                # If the heuristic fails to capture complex layouts perfectly, 
                # a more robust method is just using PyMuPDF's built-in text page sort
                # which often does a decent job:
                # page_text = page.get_text("text", sort=True)
                
                # For Phase 1, we will use the built-in sorted text which applies standard reading order heuristics
                page_text = page.get_text("text", sort=True)
                full_text.append(page_text)
                
            doc.close()
            return "\n\n".join(full_text), num_pages
        except Exception as e:
            logger.error(f"Error extracting PDF with PyMuPDF: {str(e)}")
            raise e
