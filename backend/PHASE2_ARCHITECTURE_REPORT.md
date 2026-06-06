# AI Resume Analyzer - Phase 2 (ML Core) Architecture Report

## 1. Resume Parsing Engine (NER Approach)
**Decision:** We are using **spaCy** as the foundational NLP framework, with a strategy to transition to **Transformer-based NER (RoBERTa/DeBERTa)** for production scaling.
*   **Alternatives Considered:** Regular Expressions only, Zero-shot LLM (GPT-4).
*   **Tradeoffs:** GPT-4 is too slow and expensive for millions of evaluations. Pure Regex fails on unstructured data. spaCy provides a fast, customizable pipeline where we can inject deep learning components via `spacy-transformers`.
*   **Expected Performance:** spaCy CNN/Transformer pipelines can process thousands of tokens per second on CPU/GPU, keeping latency under 200ms per resume.

## 2. Skill Extraction Engine (Hybrid Approach)
**Decision:** A Hybrid approach combining **Dictionary Matching** against a known taxonomy and **Semantic Similarity** (Embeddings) for unseen variations.
*   **Alternatives Considered:** Pure NER classification.
*   **Tradeoffs:** NER requires massive annotated datasets for every niche skill. Dictionary matching is fast but rigid. Semantic embeddings (e.g., matching "Deep Learning" to "Neural Networks") bridges the gap perfectly.
*   **Taxonomy Update Strategy:** Store taxonomy in PostgreSQL, synchronize to Redis on startup. A background cron job periodically clusters new unknown keywords from incoming resumes and prompts admins to accept them into the taxonomy.

## 3. Embedding Models & Semantic Matching
**Decision:** Chosen Model: `BAAI/bge-large-en-v1.5`.
*   **Comparison:** 
    *   *all-MiniLM-L6-v2:* Very fast, but lower semantic depth for complex engineering JD parsing.
    *   *Instructor XL:* Excellent accuracy but high GPU memory cost and latency.
    *   *OpenAI:* Ongoing API costs and data privacy concerns for PII resumes.
    *   *bge-large-en:* Top of MTEB leaderboard for retrieval, balanced size (~1.3GB), excellent local performance.
*   **Performance:** Cosine similarity via `sklearn` (vectorized) executes in microseconds. Generating the embeddings takes ~50-100ms per text block on CPU, or <10ms on GPU.
*   **Optimization:** **Redis Caching** is implemented. The MD5 hash of the text is used as a key. If a candidate updates a single line, only that line's embedding is regenerated.

## 4. ATS Scoring Framework
**Decision:** Configurable weighted linear combination of Semantic similarities (Skills 40%, Experience 30%, Projects 15%, Education 10%, Certifications 5%).
*   **Tradeoffs:** A pure ML "black box" score is unexplainable to candidates or recruiters. A weighted deterministic approach on top of semantic similarity provides transparency (we can say *why* the score is 85 - e.g., missing Docker).

## 5. MLOps & Training Infrastructure
**Decision:** **MLflow** for experiment tracking and model registry.
*   **Dataset Strategy:** 
    *   Sources: Kaggle Resume datasets mapped to our custom entities.
    *   Weak Supervision: Use Snorkel to auto-label millions of scraped resumes using heuristics, then fine-tune the Transformer.
*   **MLflow Integration:** The `train_ner.py` script logs hyperparameters (dropout, epochs), metrics (ents_p, ents_r, ents_f, loss), and saves the artifact directly to the MLflow registry.
*   **Retraining:** Drift detection monitors the confidence scores of `SkillExtractor`. If average confidence drops below 0.60 across 10,000 resumes, an alert triggers a data annotation pipeline for retraining.

## 6. Scalability & Deployment
**Architecture:** FastAPI (Async) + Redis (Cache) + Kubernetes.
*   **Batching:** For `get_batch_embeddings`, inputs are grouped. In extreme load conditions, we can implement dynamic batching (waiting 50ms to accumulate requests before passing to the GPU).
*   **Model Warmup:** In Kubernetes, the `startupProbe` ensures models (spaCy, SentenceTransformers) are fully loaded into memory before traffic is routed to the pod.
*   **Security:** Avoided using `pickle` for model loading anywhere outside of trusted MLflow boundaries. Models are quantized or served via ONNX runtime for safety and speed.
