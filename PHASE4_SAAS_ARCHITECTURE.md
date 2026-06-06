# AI Resume Analyzer - Phase 4 SaaS Architecture & Enterprise Platform

## 1. Complete SaaS Architecture

### Pattern: Domain-Driven Design (DDD) & Microservices transition
**Decision:** We are designing a monolith-first architecture via FastAPI that is structured using Domain-Driven Design (Auth, Billing, Analysis, Resumes). The frontend is built on **Next.js 15 App Router** using React Server Components (RSC).
*   **Why:** A well-structured modular monolith is easier to deploy and scale from 0 to 10k users. Once we hit 1M resumes/month, the ML pipeline (`/ml`) and PDF parsing (`/extract`) will be split into independent scalable microservices, communicating via Event-Driven Architecture (Apache Kafka or AWS SQS).
*   **Tradeoffs:** Microservices immediately add massive DevOps overhead. Monolith-first with strict module boundaries provides speed-to-market while keeping scaling options open.
*   **Scalability Implications:** We can horizontally scale the FastAPI containers dynamically based on CPU limits. Next.js handles rendering at the edge (Vercel/CDN).

## 2. Authentication System (Supabase Auth / JWT)
**Decision:** Offload Auth to Supabase (PostgreSQL RLS + GoTrue).
*   **Why:** Building secure multi-provider auth (Google, GitHub, LinkedIn, 2FA, Magic Links) from scratch is a security risk. Supabase provides enterprise-grade OAuth, Row Level Security (RLS), and JWT validation seamlessly compatible with FastAPI.
*   **Security:** JWT tokens are stored in `HttpOnly` secure cookies. We enforce RBAC (Role-Based Access Control) to distinguish between `Free`, `Pro`, `TeamAdmin`, and `SystemAdmin` roles.

## 3. Resume Management & Storage (AWS S3 / Supabase Storage)
**Decision:** PDFs/DOCXs are uploaded directly to Object Storage via pre-signed URLs.
*   **Why:** Passing 10MB PDF files through the Next.js edge and FastAPI server blocks event loops and consumes massive memory. Pre-signed URLs allow the client browser to upload directly to S3. Once uploaded, a Webhook triggers the FastAPI backend to begin Phase 1 extraction.
*   **Disaster Recovery:** S3 bucket versioning is enabled. Cross-region replication ensures data survives a single-region outage.

## 4. Multi-Tenant Database Schema (PostgreSQL)
**Decision:** Shared Database, Shared Schema with `tenant_id` (Organization ID).
*   **Why:** Easiest to maintain and aggregate analytics across.
*   **Data Isolation:** Supabase RLS policies guarantee that `user_id` or `organization_id` strictly isolates data.

## 5. Subscription & Billing Platform (Stripe)
**Decision:** Stripe Billing with Webhook Integration.
*   **Tiering Model:** 
    *   *Free:* 1 Resume, 3 Scans/month.
    *   *Pro:* 10 Resumes, Unlimited Scans, AI Rewrite.
    *   *Enterprise/Team:* Shared dashboards, pooled ATS scans, centralized billing.
*   **Architecture:** Stripe Webhooks update a `subscriptions` table in Postgres. FastAPI checks the `stripe_status` cache in Redis on every `/analyze` request to authorize the action.

## 6. Observability, Tracing, and Analytics
**Decision:** OpenTelemetry + Prometheus/Grafana + Sentry.
*   **Why:** OpenTelemetry provides vendor-agnostic distributed tracing. We can track exactly how long the `/extract` -> `/ats-score` -> `/rewrite` chain takes per user. Sentry catches Next.js and FastAPI runtime exceptions.
*   **Performance Implications:** Asynchronous telemetry offloading ensures observability adds <5ms overhead to API endpoints.

## 7. Frontend Design System & Performance
**Decision:** Tailwind CSS + Shadcn UI + Radix Primitives.
*   **Why:** Shadcn UI provides copy-paste unstyled components that give us full control over accessibility (ARIA) and enterprise branding.
*   **Performance (<2s Load):** Next.js Server Components pre-render the Dashboard. Resumes and analyses are streamed in via React `<Suspense>` so the user sees layout instantly, and heavy data loads progressively.

## 8. Deployment Infrastructure & CI/CD
**Decision:** GitHub Actions -> Docker Registry -> Kubernetes (EKS/GKE).
*   **CI/CD:** On PR merge, tests run. If passed, Docker images are built and pushed.
*   **Blue-Green Deployment:** K8s creates the new deployment. Once health checks pass, the ingress routes traffic to the new version, ensuring zero-downtime updates.
*   **Cost Optimization:** Use Spot Instances for ML worker nodes. Since extraction and scoring are stateless and fast, interrupting a node is safe (the queue will just retry).

## 9. Future Expansion Roadmap
1.  **Browser Extension:** Parse JDs directly from LinkedIn/Indeed and inject ATS scores overlay.
2.  **Automated Apply:** Auto-fill applications using the parsed structured JSON.
3.  **B2B ATS Integrations:** Sell API access to companies like Workday or Greenhouse for instant resume parsing.
