import spacy
import nltk
from nltk.corpus import stopwords
from app.core.logging import logger

# Note: In a production environment, ensure models are downloaded.
# python -m spacy download en_core_web_sm
# nltk.download('stopwords')
# nltk.download('punkt')

class TextNormalizer:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.stop_words = set(stopwords.words('english'))
        except OSError:
            logger.warning("Models not found. Downloading...")
            spacy.cli.download("en_core_web_sm")
            nltk.download('stopwords')
            nltk.download('punkt')
            self.nlp = spacy.load("en_core_web_sm")
            self.stop_words = set(stopwords.words('english'))

    def normalize(self, text: str) -> str:
        """
        Normalizes text: lowercase, tokenization, lemmatization, stop-word removal.
        """
        try:
            # Process text with spaCy
            doc = self.nlp(text.lower())
            
            normalized_tokens = []
            for token in doc:
                # Remove punctuation, spaces, and stopwords
                if not token.is_punct and not token.is_space and token.text not in self.stop_words:
                    # Lemmatization
                    normalized_tokens.append(token.lemma_)
                    
            return " ".join(normalized_tokens)
        except Exception as e:
            logger.error(f"Error normalizing text: {str(e)}")
            # Fallback to lowercasing if normalization fails
            return text.lower()

# Singleton instance
normalizer = TextNormalizer()
