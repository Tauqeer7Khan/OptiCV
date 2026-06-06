from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple

class BaseExtractor(ABC):
    @abstractmethod
    def extract_text(self, file_path: str) -> Tuple[str, int]:
        """
        Extracts text from the document.
        Returns a tuple of (extracted_text, number_of_pages).
        """
        pass
