-- Phase 1: Database Schema Recommendations for PostgreSQL / Supabase
-- This schema handles the storage of processed resume data and extraction metrics.

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table: processed_resumes
CREATE TABLE IF NOT EXISTS processed_resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    original_filename VARCHAR(255) NOT NULL,
    upload_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Extracted Structured Data
    contact_name VARCHAR(255),
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    contact_linkedin VARCHAR(255),
    contact_github VARCHAR(255),
    
    summary TEXT,
    skills JSONB DEFAULT '[]'::jsonb, -- Store list of skills
    experience JSONB DEFAULT '[]'::jsonb, -- Store structured experience
    education JSONB DEFAULT '[]'::jsonb, -- Store structured education
    projects JSONB DEFAULT '[]'::jsonb, -- Store structured projects
    certifications JSONB DEFAULT '[]'::jsonb,
    languages JSONB DEFAULT '[]'::jsonb,
    
    -- Processing Metadata
    extraction_quality_score NUMERIC(5, 2) DEFAULT 0.0,
    processing_warnings JSONB DEFAULT '[]'::jsonb,
    pages INTEGER DEFAULT 1,
    
    -- Raw Data (optional for debugging/reprocessing)
    raw_extracted_text TEXT
);

-- Indexes for common queries
CREATE INDEX idx_processed_resumes_email ON processed_resumes(contact_email);
CREATE INDEX idx_processed_resumes_upload_date ON processed_resumes(upload_date DESC);
