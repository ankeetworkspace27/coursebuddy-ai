-- =============================================
-- COURSEBUDDY DATABASE SCHEMA
-- Database: PostgreSQL (Supabase)
-- =============================================


-- =============================================
-- TABLE 1: LEADS
-- Stores customer enquiries and lead scoring.
-- =============================================

CREATE TABLE IF NOT EXISTS public.leads (

    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    full_name TEXT NOT NULL,

    email TEXT NOT NULL,

    phone TEXT,

    course_interest TEXT NOT NULL,

    experience_level TEXT NOT NULL,

    budget TEXT,

    joining_timeline TEXT NOT NULL,

    consultation_interest BOOLEAN DEFAULT FALSE,

    requirements TEXT,

    lead_score INTEGER NOT NULL DEFAULT 0
        CHECK (lead_score BETWEEN 0 AND 100),

    priority TEXT NOT NULL DEFAULT 'Cold'
        CHECK (priority IN ('Hot', 'Warm', 'Cold')),

    status TEXT NOT NULL DEFAULT 'New'
        CHECK (
            status IN (
                'New',
                'Contacted',
                'Interested',
                'Converted',
                'Closed'
            )
        ),

    ai_followup TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

);


-- =============================================
-- TABLE 2: CONVERSATIONS
-- Stores chatbot interactions and session IDs.
-- =============================================

CREATE TABLE IF NOT EXISTS public.conversations (

    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    session_id UUID NOT NULL,

    lead_id UUID REFERENCES public.leads(id)
        ON DELETE SET NULL,

    user_message TEXT NOT NULL,

    ai_response TEXT NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

);


-- =============================================
-- TABLE 3: AUTOMATION LOGS
-- Tracks automated actions and their outcomes.
-- =============================================

CREATE TABLE IF NOT EXISTS public.automation_logs (

    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    lead_id UUID REFERENCES public.leads(id)
        ON DELETE CASCADE,

    action TEXT NOT NULL,

    status TEXT NOT NULL
        CHECK (status IN ('Success', 'Failed', 'Pending')),

    details TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

);


-- =============================================
-- DATABASE INDEXES
-- Improve filtering and dashboard query speed.
-- =============================================

CREATE INDEX IF NOT EXISTS idx_leads_email
    ON public.leads(email);

CREATE INDEX IF NOT EXISTS idx_leads_priority
    ON public.leads(priority);

CREATE INDEX IF NOT EXISTS idx_leads_status
    ON public.leads(status);

CREATE INDEX IF NOT EXISTS idx_leads_created_at
    ON public.leads(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_conversations_session
    ON public.conversations(session_id, created_at);

CREATE INDEX IF NOT EXISTS idx_logs_lead_id
    ON public.automation_logs(lead_id);


-- =============================================
-- AUTOMATIC UPDATED_AT TIMESTAMP
-- Updates the timestamp whenever a lead changes.
-- =============================================

CREATE OR REPLACE FUNCTION public.update_timestamp()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    NEW.updated_at = NOW();

    RETURN NEW;

END;
$$;


DROP TRIGGER IF EXISTS update_lead_timestamp
ON public.leads;


CREATE TRIGGER update_lead_timestamp

BEFORE UPDATE ON public.leads

FOR EACH ROW

EXECUTE FUNCTION public.update_timestamp();


-- =============================================
-- DATABASE SECURITY
-- Prevent direct public access to private data.
-- Only the trusted backend will access tables.
-- =============================================

ALTER TABLE public.leads
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.conversations
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.automation_logs
ENABLE ROW LEVEL SECURITY;


REVOKE ALL ON TABLE public.leads
FROM anon, authenticated;

REVOKE ALL ON TABLE public.conversations
FROM anon, authenticated;

REVOKE ALL ON TABLE public.automation_logs
FROM anon, authenticated;


GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE public.leads,
         public.conversations,
         public.automation_logs
TO service_role;