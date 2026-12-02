
"""
CourseBuddy - Database Service

This module connects the Python backend to Supabase
and handles all database operations.

Database credentials are loaded securely from .env.
"""

from functools import lru_cache
from supabase import create_client, Client
from config import Config


# ==========================================
# DATABASE CONNECTION
# ==========================================

@lru_cache(maxsize=1)
def get_supabase() -> Client:
    """Create and reuse the Supabase client."""

    if not Config.SUPABASE_URL:
        raise RuntimeError("SUPABASE_URL is missing.")

    if not Config.SUPABASE_SERVICE_ROLE_KEY:
        raise RuntimeError("Supabase secret key is missing.")

    return create_client(
        Config.SUPABASE_URL,
        Config.SUPABASE_SERVICE_ROLE_KEY
    )


# ==========================================
# CONNECTION TEST
# ==========================================

def test_connection():
    """Check connectivity to all three tables."""

    client = get_supabase()

    tables = [
        "leads",
        "conversations",
        "automation_logs"
    ]

    results = {}

    for table in tables:

        client.table(table).select("id").limit(1).execute()

        results[table] = "Connected"

    return results


# ==========================================
# CREATE NEW LEAD
# ==========================================

def create_lead(lead_data):
    """Store a validated customer enquiry."""

    response = (
        get_supabase()
        .table("leads")
        .insert(lead_data)
        .execute()
    )

    return response.data[0]


# ==========================================
# RETRIEVE LEADS
# ==========================================

def get_leads(limit=100, offset=0):
    """Retrieve leads for the admin dashboard."""

    response = (
        get_supabase()
        .table("leads")
        .select("*")
        .order("created_at", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )

    return response.data


# ==========================================
# UPDATE EXISTING LEAD
# ==========================================

def update_lead(lead_id, update_data):
    """Update lead status or other information."""

    response = (
        get_supabase()
        .table("leads")
        .update(update_data)
        .eq("id", lead_id)
        .execute()
    )

    return response.data


# ==========================================
# SAVE AI CONVERSATIONS
# ==========================================

def save_conversation(conversation_data):
    """Store chatbot messages and AI responses."""

    response = (
        get_supabase()
        .table("conversations")
        .insert(conversation_data)
        .execute()
    )

    return response.data


# ==========================================
# SAVE AUTOMATION LOGS
# ==========================================

def save_automation_log(log_data):
    """Track automated actions and their results."""

    response = (
        get_supabase()
        .table("automation_logs")
        .insert(log_data)
        .execute()
    )

    return response.data
