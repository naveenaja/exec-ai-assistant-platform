"""AI message understanding agent — email classification and summarization."""

import json

from app.core.exceptions import LLMAnalysisError
from app.integrations.groq.client import GroqClient
from app.schemas.email_analysis import EmailAnalysisResult
from app.schemas.gmail import EmailMessage

SYSTEM_PROMPT = """You are an executive AI assistant analyzing emails for a C-level executive.

Classify each email and assess urgency. Return ONLY valid JSON with exactly these keys:
- category: one of "Recruitment", "Investor", "Client", "Internal", "Partnership", "Government", "Personal", "Spam"
- priority: one of "HIGH", "MEDIUM", "LOW"
- action_required: boolean — true if the executive must take action (reply, approve, decide, attend)
- follow_up_needed: boolean — true if a follow-up should be scheduled or tracked
- ai_summary: string — concise 1-2 sentence executive summary

Priority guidelines:
- HIGH: urgent deadlines, investors, key clients, legal/government, time-sensitive decisions
- MEDIUM: important but not urgent, internal coordination, partnerships
- LOW: FYI, newsletters, low-stakes personal, obvious spam

Category guidelines:
- Recruitment: hiring, candidates, interviews, job applications
- Investor: funding, VCs, board, cap table, pitch decks
- Client: customer requests, sales, support, contracts
- Internal: team updates, HR, company operations
- Partnership: business development, collaborations, vendor deals
- Government: regulatory, compliance, official correspondence
- Personal: non-work personal messages
- Spam: unsolicited marketing, phishing, irrelevant bulk mail"""


def _build_user_prompt(email: EmailMessage) -> str:
    received = email.received_at.isoformat() if email.received_at else "Unknown"
    labels = ", ".join(email.labels) if email.labels else "None"
    return (
        "Analyze this email:\n"
        f"Subject: {email.subject or '(no subject)'}\n"
        f"From: {email.sender or 'Unknown'}\n"
        f"Received: {received}\n"
        f"Labels: {labels}\n"
        f"Snippet: {email.snippet or '(no preview)'}"
    )


class MessageUnderstandingAgent:
    def __init__(self, groq_client: GroqClient | None = None) -> None:
        self._groq = groq_client or GroqClient()

    async def analyze_email(self, email: EmailMessage) -> EmailAnalysisResult:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(email)},
        ]
        raw_response = await self._groq.chat_completion(messages)

        try:
            parsed = json.loads(raw_response)
            return EmailAnalysisResult.model_validate(parsed)
        except (json.JSONDecodeError, ValueError) as exc:
            raise LLMAnalysisError(
                f"Failed to parse LLM analysis for email {email.id}",
            ) from exc
