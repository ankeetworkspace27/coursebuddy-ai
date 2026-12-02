
"""
CourseBuddy - AI-Powered Business Automation Assistant

Main application entry point.
Handles website routes, AI conversations and database storage.
"""
import secrets
import hmac

from functools import wraps
from flask import redirect, url_for
from services.automation import run_followup_automation
import logging
from uuid import uuid4

from flask import (
    Flask,
    render_template,
    jsonify,
    request,
    session
)

from supabase import create_client

from config import Config
from services.ai_service import generate_ai_response

import re

from services.lead_scoring import (
    calculate_lead_score,
    VALID_COURSES,
    TIMELINE_SCORES,
    BUDGET_SCORES
)


# ==========================================
# 1. APPLICATION INITIALISATION
# ==========================================

app = Flask(__name__)
app.config.from_object(Config)
# ==========================================
# SESSION SECURITY CONFIGURATION
# ==========================================

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=3600
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=16384
)

logging.basicConfig(level=logging.INFO)


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

supabase = create_client(
    Config.SUPABASE_URL,
    Config.SUPABASE_SERVICE_ROLE_KEY
)


# ==========================================
# 3. WEBSITE ROUTES
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# 4. HEALTH CHECK API
# ==========================================

@app.route("/api/health")
def health_check():

    return jsonify({
        "application": "CourseBuddy",
        "status": "success",
        "version": "1.0.0",
        "message": "CourseBuddy backend is running."
    })


# ==========================================
# 5. CONVERSATION SESSION
# ==========================================
# Each visitor receives a unique session ID.
# This keeps different visitors' chats separate.

def get_chat_session():

    if "chat_session_id" not in session:

        session["chat_session_id"] = str(uuid4())

    return session["chat_session_id"]


# ==========================================
# 6. LOAD CONVERSATION MEMORY
# ==========================================
# Retrieve the latest five conversation pairs
# from Supabase for personalised responses.

def load_chat_history(session_id):

    result = (
        supabase.table("conversations")
        .select("user_message, ai_response")
        .eq("session_id", session_id)
        .order("created_at", desc=True)
        .limit(5)
        .execute()
    )

    history = []

    for row in reversed(result.data or []):

        history.append({
            "role": "user",
            "text": row["user_message"]
        })

        history.append({
            "role": "model",
            "text": row["ai_response"]
        })

    return history


# ==========================================
# 7. AI CHATBOT API
# ==========================================

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "success": False,
            "error": "Invalid request."
        }), 400

    message = data.get("message", "")

    if not isinstance(message, str):

        return jsonify({
            "success": False,
            "error": "Message must be text."
        }), 400

    message = message.strip()

    if not message or len(message) > 2000:

        return jsonify({
            "success": False,
            "error": "Enter a message between 1 and 2000 characters."
        }), 400

    try:

        session_id = get_chat_session()

        history = load_chat_history(session_id)

        reply = generate_ai_response(
            message,
            history
        )

        # Permanently save the conversation.
        supabase.table("conversations").insert({
            "session_id": session_id,
            "user_message": message,
            "ai_response": reply
        }).execute()

        return jsonify({
            "success": True,
            "reply": reply
        })

    except Exception as error:

        app.logger.error(
            "Chat request failed: %s",
            type(error).__name__
        )

        return jsonify({
            "success": False,
            "error": (
                "CourseBuddy AI is temporarily unavailable. "
                "Please try again shortly."
            )
        }), 503


# ==========================================
# 8. RESTORE PREVIOUS CONVERSATION
# ==========================================

@app.route("/api/chat/history")
def chat_history():

    try:

        session_id = get_chat_session()

        return jsonify({
            "success": True,
            "history": load_chat_history(session_id)
        })

    except Exception:

        return jsonify({
            "success": False,
            "error": "Unable to load conversation."
        }), 503


# ==========================================
# 9. START NEW CONVERSATION
# ==========================================
# Starts a fresh session without deleting
# previous database records.

@app.route("/api/chat/reset", methods=["POST"])
def reset_chat():

    session["chat_session_id"] = str(uuid4())

    return jsonify({
        "success": True
    })


# ==========================================
# 10. LOCAL DEVELOPMENT SERVER
# ==========================================


# ==========================================
# LEAD CAPTURE AND INTELLIGENT SCORING API
# ==========================================

@app.route("/api/leads", methods=["POST"])
def create_lead():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid request."
        }), 400

    # Extract and clean customer information.

    def clean(field):
        value = data.get(field, "")
        return value.strip() if isinstance(value, str) else ""

    lead = {
        "full_name": clean("full_name"),
        "email": clean("email").lower(),
        "phone": clean("phone"),
        "course_interest": clean("course_interest"),
        "experience_level": clean("experience_level"),
        "budget": clean("budget"),
        "joining_timeline": clean("joining_timeline"),
        "consultation_interest": (
            data.get("consultation_interest") is True
        ),
        "requirements": clean("requirements")
    }

    # ======================================
    # VALIDATE CUSTOMER INFORMATION
    # ======================================

    required_fields = [
        "full_name",
        "email",
        "course_interest",
        "experience_level",
        "joining_timeline"
    ]

    for field in required_fields:

        if not lead[field]:

            return jsonify({
                "success": False,
                "error": f"Please complete {field.replace('_', ' ')}."
            }), 400

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        lead["email"]
    ):

        return jsonify({
            "success": False,
            "error": "Please enter a valid email address."
        }), 400

    if lead["phone"]:

        digits = re.sub(r"\D", "", lead["phone"])

        if (
            not re.fullmatch(r"\+?[\d ()-]+", lead["phone"])
            or not 10 <= len(digits) <= 15
            or len(set(digits)) <= 1
        ):

            return jsonify({
                "success": False,
                "error": "Please enter a valid phone number."
            }), 400

    if lead["course_interest"] not in (
        VALID_COURSES | {"Not sure yet"}
    ):

        return jsonify({
            "success": False,
            "error": "Please select a valid course."
        }), 400

    if lead["joining_timeline"] not in TIMELINE_SCORES:

        return jsonify({
            "success": False,
            "error": "Please select a joining timeline."
        }), 400

    if lead["budget"] not in BUDGET_SCORES:

        return jsonify({
            "success": False,
            "error": "Please select a valid budget."
        }), 400

    if lead["experience_level"] not in {
        "Complete beginner",
        "Some experience",
        "Working professional",
        "Career switcher"
    }:

        return jsonify({
            "success": False,
            "error": "Please select your experience level."
        }), 400

    if (
        len(lead["full_name"]) > 100
        or len(lead["email"]) > 254
        or len(lead["phone"]) > 30
        or len(lead["requirements"]) > 2000
    ):

        return jsonify({
            "success": False,
            "error": "One or more fields are too long."
        }), 400

    try:

        # ==================================
        # CALCULATE LEAD SCORE
        # ==================================

        scoring = calculate_lead_score(lead)

        lead["lead_score"] = scoring["lead_score"]
        lead["priority"] = scoring["priority"]
        lead["status"] = "New"

        # ==================================
        # SAVE CUSTOMER IN SUPABASE
        # ==================================

        result = (
            supabase.table("leads")
            .insert(lead)
            .execute()
        )

        saved_lead = result.data[0]
        lead_id = saved_lead["id"]

    except Exception as error:

        app.logger.error(
            "Lead creation failed: %s",
            type(error).__name__
        )

        return jsonify({
            "success": False,
            "error": "Unable to submit enquiry. Please try again."
        }), 503

    # ======================================
    # LINK EXISTING AI CONVERSATIONS
    # ======================================

    session_id = session.get("chat_session_id")

    if session_id:

        try:

            supabase.table("conversations").update({
                "lead_id": lead_id
            }).eq(
                "session_id", session_id
            ).is_(
                "lead_id", "null"
            ).execute()

        except Exception:

            app.logger.warning(
                "Lead saved, but conversation linking failed."
            )

    # ======================================
    # RECORD AUTOMATION ACTIVITY
    # ======================================

    try:

        supabase.table("automation_logs").insert({
            "lead_id": lead_id,
            "action": "Automatic Lead Scoring",
            "status": "Success",
            "details": (
                f"Score: {scoring['lead_score']}/100. "
                f"Priority: {scoring['priority']}. "
                f"{scoring['recommended_action']}"
            )
        }).execute()

    except Exception:

        app.logger.warning(
            "Lead saved, but automation logging failed."
        )

    
    # ======================================
    # AI-POWERED FOLLOW-UP AUTOMATION
    # ======================================

    try:

        automation_result = run_followup_automation(
            supabase,
            saved_lead
        )

        if automation_result.get("success"):

            app.logger.info(
                "AI follow-up generated for lead %s",
                lead_id
            )

        else:

            app.logger.warning(
                "AI follow-up generation failed for lead %s",
                lead_id
            )

    except Exception as error:

        app.logger.warning(
            "Follow-up automation error: %s",
            type(error).__name__
        )

    # Store the lead ID in the browser session.

    session["lead_id"] = lead_id

    # Return confirmation to the customer.
    # Internal lead scores are not shown publicly.

    return jsonify({
        "success": True,
        "message": (
            "Thank you! Your enquiry has been received. "
            "Our guidance team will connect with you."
        )
    }), 201


# ==========================================
# ADMIN AUTHENTICATION
# ==========================================

def admin_required(function):

    @wraps(function)
    def protected_route(*args, **kwargs):

        if not session.get("admin_authenticated"):

            return redirect(url_for("admin_login"))

        return function(*args, **kwargs)

    return protected_route


# ==========================================
# ADMIN LOGIN PAGE
# ==========================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if session.get("admin_authenticated"):

        return redirect(url_for("admin_dashboard"))

    error = None

    # Generate a CSRF token to protect the login form.

    if "csrf_token" not in session:

        session["csrf_token"] = secrets.token_hex(32)

    if request.method == "POST":

        submitted_token = request.form.get(
            "csrf_token", ""
        )

        expected_token = session.get(
            "csrf_token", ""
        )

        if not hmac.compare_digest(
            submitted_token.encode("utf-8"),
            expected_token.encode("utf-8")
        ):

            return "Invalid security token.", 400

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        configured_username = Config.ADMIN_USERNAME
        configured_password = Config.ADMIN_PASSWORD

        # Never allow login with an empty password.

        if not configured_password:

            error = "Admin credentials are not configured."

        else:

            valid_username = hmac.compare_digest(
                username.encode("utf-8"),
                configured_username.encode("utf-8")
            )

            valid_password = hmac.compare_digest(
                password.encode("utf-8"),
                configured_password.encode("utf-8")
            )

            if valid_username and valid_password:

                # Clear old session data before login.

                session.clear()

                session["admin_authenticated"] = True

                session["admin_username"] = username

                session["csrf_token"] = (
                    secrets.token_hex(32)
                )

                session.permanent = True

                return redirect(
                    url_for("admin_dashboard")
                )

            error = "Invalid username or password."

    return render_template(
        "login.html",
        error=error,
        csrf_token=session["csrf_token"]
    )


# ==========================================
# PROTECTED ADMIN DASHBOARD
# ==========================================

@app.route("/admin")
@admin_required
def admin_dashboard():

    return render_template(
        "admin.html",
        admin_username=session.get("admin_username"),
        csrf_token=session.get("csrf_token")
    )


# ==========================================
# ADMIN LOGOUT
# ==========================================

@app.route("/admin/logout", methods=["POST"])
@admin_required
def admin_logout():

    submitted_token = request.form.get(
        "csrf_token", ""
    )

    expected_token = session.get(
        "csrf_token", ""
    )

    if not hmac.compare_digest(
        submitted_token.encode("utf-8"),
        expected_token.encode("utf-8")
    ):

        return "Invalid security token.", 400

    session.clear()

    return redirect(url_for("admin_login"))


# ==========================================
# ADMIN DASHBOARD DATA API
# ==========================================

@app.route("/api/admin/dashboard", methods=["GET"])
def admin_dashboard_data():

    # Prevent unauthorised access to customer data.

    if not session.get("admin_authenticated"):
        return jsonify({
            "success": False,
            "message": "Authentication required."
        }), 401

    try:

        # Retrieve database records in batches.

        def fetch_records(table, columns="*"):

            records = []
            offset = 0
            batch_size = 500

            while True:

                result = (
                    supabase.table(table)
                    .select(columns)
                    .order("created_at", desc=True)
                    .order("id", desc=True)
                    .range(
                        offset,
                        offset + batch_size - 1
                    )
                    .execute()
                )

                batch = result.data or []
                records.extend(batch)

                if len(batch) < batch_size:
                    break

                offset += batch_size

            return records

        # Fetch customer enquiries.

        leads = fetch_records("leads")

        # Fetch automation activity.

        automation_logs = fetch_records(
            "automation_logs"
        )

        # Fetch conversation records.

        conversations = fetch_records(
            "conversations"
        )

        # Calculate dashboard statistics.

        total_leads = len(leads)

        hot_leads = sum(
            1 for lead in leads
            if lead.get("priority") == "Hot"
        )

        warm_leads = sum(
            1 for lead in leads
            if lead.get("priority") == "Warm"
        )

        cold_leads = sum(
            1 for lead in leads
            if lead.get("priority") == "Cold"
        )

        converted_leads = sum(
            1 for lead in leads
            if lead.get("status") == "Converted"
        )

        average_score = round(
            sum(
                lead.get("lead_score") or 0
                for lead in leads
            ) / total_leads, 1
        ) if total_leads else 0

        conversion_rate = round(
            converted_leads / total_leads * 100, 1
        ) if total_leads else 0

        # Count generated AI follow-ups.

        generated_followups = sum(
            1 for lead in leads
            if lead.get("ai_followup")
        )

        # Calculate course popularity.

        course_popularity = {}

        for lead in leads:

            course = (
                lead.get("course_interest")
                or "Other"
            )

            course_popularity[course] = (
                course_popularity.get(course, 0) + 1
            )

        # Calculate automation performance.

        successful_automations = sum(
            1 for log in automation_logs
            if log.get("status") == "Success"
        )

        automation_success_rate = round(
            successful_automations
            / len(automation_logs) * 100, 1
        ) if automation_logs else 0

        # Return live dashboard data.

        response = jsonify({

            "success": True,

            "statistics": {

                "total_leads": total_leads,
                "hot_leads": hot_leads,
                "warm_leads": warm_leads,
                "cold_leads": cold_leads,

                "converted_leads": converted_leads,
                "average_score": average_score,
                "conversion_rate": conversion_rate,

                "generated_followups": generated_followups,

                "total_conversations": len(
                    conversations
                ),

                "total_automations": len(
                    automation_logs
                ),

                "automation_success_rate":
                    automation_success_rate

            },

            "course_popularity": course_popularity,

            "leads": leads,

            "automation_logs": automation_logs,

            "conversations": conversations

        })

        # Prevent caching of private customer data.

        response.headers["Cache-Control"] = "no-store"

        return response

    except Exception as error:

        app.logger.error(
            "Dashboard data error: %s",
            type(error).__name__
        )

        return jsonify({
            "success": False,
            "message": "Unable to load dashboard data."
        }), 500


# ==========================================
# SMART LEAD MANAGEMENT
# ==========================================

from uuid import UUID
from services.database import update_lead, save_automation_log


VALID_LEAD_STATUSES = {
    "New",
    "Contacted",
    "Interested",
    "Converted",
    "Closed"
}


# ==========================================
# ADMIN API SECURITY
# ==========================================

def admin_write_required(function):

    @wraps(function)
    def protected_route(*args, **kwargs):

        if not session.get("admin_authenticated"):

            return jsonify({
                "success": False,
                "message": "Authentication required."
            }), 401

        submitted_token = request.headers.get(
            "X-CSRF-Token", ""
        )

        expected_token = session.get(
            "csrf_token", ""
        )

        if (
            not expected_token
            or not submitted_token
            or not hmac.compare_digest(
                submitted_token.encode("utf-8"),
                expected_token.encode("utf-8")
            )
        ):

            return jsonify({
                "success": False,
                "message": "Invalid security token."
            }), 403

        return function(*args, **kwargs)

    return protected_route


# ==========================================
# RETRIEVE A SINGLE LEAD
# ==========================================

def find_lead(lead_id):

    try:

        lead_id = str(UUID(lead_id))

    except (ValueError, TypeError):

        return None

    result = (
        supabase.table("leads")
        .select("*")
        .eq("id", lead_id)
        .limit(1)
        .execute()
    )

    return result.data[0] if result.data else None


# ==========================================
# UPDATE CUSTOMER STATUS
# ==========================================

@app.route(
    "/api/admin/leads/<lead_id>/status",
    methods=["PATCH"]
)
@admin_write_required
def admin_update_lead_status(lead_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    new_status = data.get("status")

    if (
        not isinstance(new_status, str)
        or new_status not in VALID_LEAD_STATUSES
    ):

        return jsonify({
            "success": False,
            "message": "Invalid lead status."
        }), 400

    try:

        lead = find_lead(lead_id)

        if not lead:

            return jsonify({
                "success": False,
                "message": "Lead not found."
            }), 404

        old_status = lead["status"]

        if old_status == new_status:

            return jsonify({
                "success": True,
                "message": "Status is already up to date."
            })

        updated = update_lead(
            lead["id"],
            {"status": new_status}
        )

        if not updated:

            return jsonify({
                "success": False,
                "message": "Lead could not be updated."
            }), 409

    except Exception as error:

        app.logger.error(
            "Status update failed: %s",
            type(error).__name__
        )

        return jsonify({
            "success": False,
            "message": "Unable to update lead status."
        }), 500

    # Record the status change in automation logs.

    try:

        save_automation_log({
            "lead_id": lead["id"],
            "action": "Lead Status Update",
            "status": "Success",
            "details": (
                f"Status changed from {old_status} "
                f"to {new_status} by "
                f"{session.get('admin_username', 'admin')}."
            )
        })

    except Exception:

        app.logger.warning(
            "Status updated but logging failed."
        )

        return jsonify({
            "success": True,
            "message": "Status updated, but activity logging failed."
        })

    return jsonify({
        "success": True,
        "message": "Lead status updated successfully."
    })


# ==========================================
# GENERATE OR REGENERATE AI FOLLOW-UP
# ==========================================

@app.route(
    "/api/admin/leads/<lead_id>/followup",
    methods=["POST"]
)
@admin_write_required
def admin_generate_followup(lead_id):

    try:

        lead = find_lead(lead_id)

        if not lead:

            return jsonify({
                "success": False,
                "message": "Lead not found."
            }), 404

        # Avoid generating sales follow-ups for
        # customers who have converted or closed.

        if lead["status"] in {"Converted", "Closed"}:

            return jsonify({
                "success": False,
                "message": (
                    "Follow-up generation is disabled "
                    "for converted or closed leads."
                )
            }), 409

        result = run_followup_automation(
            supabase,
            lead
        )

        if not result.get("success"):

            return jsonify({
                "success": False,
                "message": "AI generation failed. Please retry."
            }), 503

        return jsonify({
            "success": True,
            "followup": result["message"],
            "message": result.get(
                "warning",
                "AI follow-up generated successfully."
            )
        })

    except Exception as error:

        app.logger.error(
            "Follow-up request failed: %s",
            type(error).__name__
        )

        return jsonify({
            "success": False,
            "message": "Unable to generate follow-up."
        }), 503



if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
