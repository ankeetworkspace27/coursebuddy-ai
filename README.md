# ✳ CourseBuddy — AI-Powered Business Automation Assistant

**Find your path. Build your future.**

CourseBuddy is an AI-powered educational guidance and business automation platform designed to help students discover suitable career paths while helping educational businesses manage customer enquiries, automate lead qualification and generate personalised follow-ups.

## 1. Project Objective

The objective of CourseBuddy is to reduce repetitive customer support and sales operations through artificial intelligence, automated lead management and centralised business analytics.

## 2. Key Features

### AI Career Guidance Assistant
- Conversational AI powered by Google Gemini.
- Context-aware course recommendations.
- English, Hindi and Hinglish support.
- Knowledge-base-driven responses.
- Automatic model fallback for temporary server errors.

### Customer Lead Management
- Structured customer enquiry form.
- Persistent PostgreSQL database storage.
- Automatic lead scoring from 0 to 100.
- Hot, Warm and Cold lead classification.
- Customer lifecycle management.

### Business Automation
- AI-generated personalised follow-up messages.
- Priority-based customer engagement.
- Automated activity logging.
- Follow-up generation and regeneration.
- Recommended next actions based on customer status.

### Admin Intelligence Dashboard
- Password-protected administrator access.
- Total enquiries and lead distribution.
- Average lead score.
- Customer conversion rate.
- Course popularity analysis.
- AI conversation history.
- Automation performance tracking.
- Smart Action customer management.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | PostgreSQL, Supabase |
| Artificial Intelligence | Google Gemini API |
| Knowledge Base | JSON |
| Authentication | Flask Sessions |
| Version Control | Git and GitHub |
| Production Server | Gunicorn |
| Planned Deployment | Render |

## 4. System Architecture

```mermaid
flowchart TD
    A[Customer Website] --> B[Flask Backend]
    B --> C[Gemini AI]
    B --> D[Lead Scoring Engine]
    C --> E[Course Knowledge Base]
    D --> F[Supabase PostgreSQL]
    B --> F
    F --> G[Admin Dashboard]
    G --> H[Smart Action Engine]
    H --> B
```

## 5. Database Structure

The application uses three relational database tables:

- **leads:** Customer enquiries, lead scores, priorities, customer statuses and AI-generated follow-ups.
- **conversations:** Customer messages, AI responses and conversation session identifiers.
- **automation_logs:** Automated actions, execution outcomes and timestamps.

The database schema is available in `database/schema.sql`.

## 6. Project Structure

```text
COURSEBUDDYAI/
├── data/
│   └── knowledge_base.json
├── database/
│   └── schema.sql
├── docs/
├── services/
│   ├── ai_service.py
│   ├── automation.py
│   ├── database.py
│   └── lead_scoring.py
├── static/
│   ├── css/
│   ├── images/
│   └── js/
├── templates/
│   ├── index.html
│   ├── login