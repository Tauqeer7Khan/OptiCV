# AI Resume Analyzer - Phase 1 Architecture & Implementation Report

## 1. Architectural Decisions

### 1.1 Backend Framework: FastAPI
**Decision:** FastAPI was chosen for the backend over Django or Flask.
**Reasoning:** FastAPI is built on Starlette and Pydantic, providing asynchronous support out of the box. Its high performance, automatic OpenAPI documentation generation, and native data validation using Pydantic schemas make it ideal for building robust ML-driven APIs.

### 1.2 Extraction Strategy
**Decision:** PyMuPDF as Primary, `pdfminer.six` as Fallback.
**Reasoning:** PyMuPDF (`fitz`) is extremely fast and provides access to raw document blocks, coordinates, and images. It is excellent for layout reconstruction (e.g., handling multi-column formats by sorting blocks spatially). However, for complex or corrupt PDFs, `pdfminer.six` serves as a reliable pure-Python fallback. For DOCX, `python-docx` is the standard and handles paragraph/table hierarchies efficiently.

### 1.3 Text Processing Pipeline
**Decision:** Regular Expressions (Cleaning) + spaCy/NLTK (Normalization).
**Reasoning:** 
- **Cleaning:** Regex is the most efficient way to strip zero-width characters, multiple spaces, and OCR noise.
- **Normalization:** spaCy is robust for tokenization and lemmatization. NLTK provides extensive stop-word dictionaries. This combination ensures that the extracted text is standardized for future NLP processing tasks (like NER or ATS scoring in later phases).

### 1.4 Section Detection Strategy
**Decision:** Rule-based heuristics and Regex matching over immediate ML classification.
**Reasoning:** For Phase 1, rule-based matching using common header terminology (e.g., "Experience", "Education") is highly performant and predictable. This deterministic approach avoids the overhead of running transformer models just to slice the document. The text blocks under these headers are retained, preserving the exact paragraph structures.

---

## 2. Production Deployment Recommendations

1. **Gunicorn with Uvicorn Workers:**
   In production, do not run `uvicorn` directly as the primary process manager. Instead, use Gunicorn with Uvicorn workers to ensure process management and automatic restarts.
   ```bash
   gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

2. **Container Orchestration (Kubernetes/ECS):**
   Deploy the Dockerized FastAPI application using Kubernetes (K8s) or AWS ECS. This allows you to manage rolling updates, handle container failures gracefully, and inject environment variables securely via Secrets.

3. **Storage Strategy:**
   Currently, the application stores temporary files locally. In production, configure the application to upload the files directly to a cloud storage bucket (e.g., AWS S3, Google Cloud Storage) or process them completely in memory if they are small enough, to keep the container stateless.

---

## 3. Scalability Recommendations

1. **Asynchronous Task Queues (Celery / Redis):**
   Document extraction and NLP processing are CPU-bound tasks. To prevent blocking the main FastAPI event loop under heavy load, offload the processing pipeline to a task queue like Celery backed by Redis or RabbitMQ. The upload endpoint should return a `job_id`, and a separate polling endpoint/webhook should notify the client when the structured JSON is ready.

2. **Horizontal Scaling:**
   Because the ML models (spaCy) consume memory, ensure that each container has an adequate memory limit (e.g., 1GB-2GB). Horizontally scale the worker containers based on CPU and memory utilization metrics.

3. **Database Connection Pooling:**
   When connecting to PostgreSQL (Supabase), use a connection pooler like `PgBouncer` or an ORM with built-in pooling (e.g., SQLAlchemy via `asyncpg`) to handle numerous concurrent database connections without overwhelming the database server.

---

## 4. Security Recommendations

1. **File Upload Validation:**
   - **MIME Type Validation:** Do not rely solely on the file extension (e.g., `.pdf`). Use a library like `python-magic` to inspect the magic bytes of the file to verify it is genuinely a PDF or DOCX file.
   - **Size Limits:** Enforce strict file size limits (e.g., 10MB) via reverse proxies (Nginx/HAProxy) and application-level middleware to prevent Denial of Service (DoS) attacks.

2. **Sanitization:**
   - Extracted text should be treated as untrusted user input. If this text is ever rendered back to an admin interface or frontend, ensure it is properly escaped to prevent Cross-Site Scripting (XSS).

3. **Rate Limiting:**
   - Implement rate limiting on the `/upload-resume` endpoint using libraries like `slowapi` or at the API Gateway level (e.g., Cloudflare, AWS API Gateway) to prevent abuse and excessive resource consumption.

4. **Least Privilege Container Security:**
   - Ensure the Docker container runs as a non-root user.
   - Keep the base image (`python:3.12-slim`) updated to patch OS-level vulnerabilities.
