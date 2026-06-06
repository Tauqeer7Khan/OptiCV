# 🚀 OptiCV: Production-Grade AI Resume Analyzer & SaaS Platform

OptiCV is an advanced, enterprise-grade SaaS application designed to analyze, optimize, and score resumes using state-of-the-art NLP models, hybrid keyword matching, and Multi-Agent LLM feedback. 

---

## 📖 Table of Contents
1. [Key Features](#-key-features)
2. [SaaS Architecture Overview](#%EF%B8%8F-saas-architecture-overview)
3. [Deep Dive: The 4 Phases of OptiCV](#-deep-dive-the-4-phases-of-opticv)
4. [Tech Stack](#-tech-stack)
5. [Getting Started & Local Run](#-getting-started--local-run)
6. [CI/CD & Deployment](#-cicd--deployment)

---

## ✨ Key Features
- **Deterministic & AI Hybrid Scoring:** High-speed heuristic check + deep semantic evaluation of matching job descriptions.
- **XYZ Formula Rewrite Suggestions:** Side-by-side AI comparisons to turn flat bullet points (e.g. *"Responsible for writing code"*) into high-impact metrics (e.g. *"Accomplished 15% latency reduction by optimizing database queries"*).
- **Multi-Agent Review Panel:** Concurrent async reviews from specialized AI agents: Recruiter, Hiring Manager, ATS Expert, and Career Coach.
- **Enterprise SaaS Ready:** Built-in multi-tenant organization structure, Stripe Billing engine, and Supabase JWT authentication.

---

## 🛠️ SaaS Architecture Overview

```mermaid
graph TD
    Client[Next.js 15 Client App] -->|Direct S3 Upload| Storage[Supabase / S3 Bucket]
    Client -->|API Requests| FastAPI[FastAPI Monolith]
    
    FastAPI -->|JWT Validate| Supabase[Supabase Auth & Database]
    FastAPI -->|Cache Queries| Redis[Redis Local Cache]
    
    subgraph AI Engines
        FastAPI -->|Async Run| LLM[LiteLLM Provider API Router]
        FastAPI -->|Vector Scoring| SentenceTransformers[SentenceTransformers BGE-1.5]
    end
    
    LLM -->|Concurrent Prompts| Agents[Recruiter / Coach / ATS Expert / Manager]
```

---

## 🔍 Deep Dive: The 4 Phases of OptiCV

### Phase 1: Ingestion & Layout Reconstruction
- Converts PDFs or Word Documents into normalized, clean plaintext.
- Leverages `PyMuPDF` and `pdfminer.six` to parse sections accurately without losing layout hierarchies (Header, Summary, Experience, Skills, Education).

### Phase 2: Natural Language Processing (NLP) Core
- Utilizes custom `spaCy` NER pipelines and dictionary-based semantic similarity check to extract skills.
- Implements `SentenceTransformers` (`bge-large-en-v1.5`) to create vector embeddings of resumes and Job Descriptions, computing a context-aware **Cosine Similarity Match**.

### Phase 3: AI Diagnostics & Feedback Layer
- Leverages `LiteLLM` to orchestrate models (OpenAI, Anthropic, Gemini) through standardized JSON output schemas.
- Implements an async Multi-Agent panel to perform recruiter diagnostics, keyword gap analysis, and compile a personalized "Improvement Roadmap".

### Phase 4: Full Multi-Tenant SaaS
- Integrates complete user registration, Magic Link login, and session management.
- Standardizes B2B organizational roles, Stripe subscription levels, and API tracking databases.

---

## 💻 Tech Stack

- **Frontend:** Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, Lucide React, Recharts.
- **Backend:** FastAPI (Python 3.12), Pydantic v2, PostgreSQL (Supabase), Redis.
- **ML/NLP:** spaCy, PyMuPDF, SentenceTransformers, MLflow.
- **Observability:** Langfuse, Sentry, OpenTelemetry.

---

## 🚀 Getting Started & Local Run

### Prerequisites
- Node.js (v20+)
- Python (3.12+)

### Step 1: Run the Backend
1. Go to the backend folder:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your environment keys in `.env` (like `OPENAI_API_KEY`, `DATABASE_URL`).
4. Start the server:
   ```bash
   uvicorn main:app --reload
   ```

### Step 2: Run the Frontend
1. Go to the frontend folder:
   ```bash
   cd ../frontend
   ```
2. Install packages:
   ```bash
   npm install --legacy-peer-deps
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
4. Open your browser to `http://localhost:3001/dashboard`.

---

## 🚢 CI/CD & Deployment
- Automated tests run on push to main via **GitHub Actions**.
- Pushes Docker container to registry and rolls out blue-green updates to **Kubernetes (EKS)**.
- Infrastructure configured for zero-downtime, horizontally-scalable workloads.
