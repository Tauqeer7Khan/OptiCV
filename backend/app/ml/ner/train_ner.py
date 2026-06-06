import spacy
from spacy.training.example import Example
import random
import mlflow
import json
from pathlib import Path
from app.core.ml_config import ml_settings
from app.core.logging import logger

class NERTrainer:
    def __init__(self, output_dir: str = "models/custom_ner"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        # Using a blank model for Phase 2 demonstration. In production, fine-tune RoBERTa/DeBERTa.
        self.nlp = spacy.blank("en")
        
        if "ner" not in self.nlp.pipe_names:
            self.ner = self.nlp.add_pipe("ner", last=True)
        else:
            self.ner = self.nlp.get_pipe("ner")

        # Set up MLflow
        mlflow.set_tracking_uri(ml_settings.MLFLOW_TRACKING_URI)
        mlflow.set_experiment(ml_settings.EXPERIMENT_NAME)

    def load_dataset(self, filepath: str):
        """
        Loads dataset in JSON format:
        [{"text": "...", "entities": [[start, end, label], ...]}]
        """
        with open(filepath, 'r') as f:
            data = json.load(f)
        return data

    def train(self, train_data, epochs: int = 10, dropout: float = 0.5):
        # Add labels
        for _, annotations in train_data:
            for ent in annotations.get("entities"):
                self.ner.add_label(ent[2])

        optimizer = self.nlp.begin_training()
        
        with mlflow.start_run():
            mlflow.log_param("epochs", epochs)
            mlflow.log_param("dropout", dropout)
            mlflow.log_param("model_type", "spacy_blank")

            for epoch in range(epochs):
                random.shuffle(train_data)
                losses = {}
                for text, annotations in train_data:
                    doc = self.nlp.make_doc(text)
                    example = Example.from_dict(doc, annotations)
                    self.nlp.update(
                        [example],
                        drop=dropout,
                        sgd=optimizer,
                        losses=losses
                    )
                
                logger.info(f"Epoch {epoch+1} - Losses: {losses}")
                mlflow.log_metric("ner_loss", losses.get("ner", 0.0), step=epoch)

            # Save model
            self.nlp.to_disk(self.output_dir)
            mlflow.log_artifact(str(self.output_dir))
            logger.info(f"Model saved to {self.output_dir}")

    def evaluate(self, test_data):
        # Implementation for evaluating Precision, Recall, F1
        scorer = self.nlp.evaluate([Example.from_dict(self.nlp.make_doc(t), a) for t, a in test_data])
        metrics = {
            "ents_p": scorer["ents_p"],
            "ents_r": scorer["ents_r"],
            "ents_f": scorer["ents_f"]
        }
        logger.info(f"Evaluation Metrics: {metrics}")
        with mlflow.start_run(nested=True):
            mlflow.log_metrics(metrics)
        return metrics

if __name__ == "__main__":
    # Dummy data for demonstration
    TRAIN_DATA = [
        ("I have 5 years of experience in Python and Machine Learning.", {"entities": [(34, 40, "SKILL"), (45, 61, "SKILL")]}),
        ("Graduated from MIT with a degree in Computer Science.", {"entities": [(15, 18, "UNIVERSITY"), (36, 52, "DEGREE")]})
    ]
    trainer = NERTrainer()
    trainer.train(TRAIN_DATA, epochs=5)
    trainer.evaluate(TRAIN_DATA)
