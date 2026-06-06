import re
from app.core.logging import logger

class TextCleaner:
    @staticmethod
    def clean(text: str) -> str:
        """
        Cleans extracted text by removing noise, extra whitespace, etc.
        """
        try:
            # Remove zero-width spaces and other hidden characters
            text = re.sub(r'[\u200b\u200e\u200f\ufeff]', '', text)
            
            # Remove HTML artifacts if any
            text = re.sub(r'<[^>]+>', '', text)
            
            # Replace multiple spaces with a single space
            text = re.sub(r'[ \t]+', ' ', text)
            
            # Replace multiple newlines with double newline (preserve paragraph breaks)
            text = re.sub(r'\n\s*\n', '\n\n', text)
            
            # Remove unnecessary symbols (keep bullet points, punctuation, brackets)
            # A bullet point can be bullet (•), dash (-), asterisk (*), etc.
            # Remove unusual control characters
            text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error cleaning text: {str(e)}")
            return text
