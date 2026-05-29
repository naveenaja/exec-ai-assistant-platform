"""Relationship intelligence service using Gmail and Groq."""

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parseaddr

from app.core.exceptions import LLMAnalysisError
from app.core.logging import get_logger
from app.integrations.groq.client import GroqClient
from app.models.user import User
from app.schemas.gmail import EmailMessage
from app.schemas.relationship import (
    ContactRelationship,
    LLMRelationshipBatchResult,
    RelationshipResponse,
    RelationshipType,
)
from app.services.gmail_service import GmailService

logger = get_logger(__name__)

DEFAULT_EMAIL_LIMIT = 20
MAX_SNIPPET_CHARS = 200
CLASSIFICATION_MAX_TOKENS = 800

VALID_RELATIONSHIP_TYPES = {item.value for item in RelationshipType}

EXCLUDED_LABELS = {"SPAM", "TRASH"}

SYSTEM_PROMPT = """You are an executive relationship intelligence AI analyzing email contacts.

Given sender profiles grouped from recent Gmail activity, classify each contact.

Return ONLY valid JSON:
{
  "contacts": [
    {
      "index": 0,
      "relationship_type": "Recruitment" | "Client" | "Investor" | "Internal Team" | "Vendor" | "Networking" | "Strategic Partnership",
      "importance_score": 0-100,
      "pending_followup": true | false
    }
  ]
}

Scoring guidelines:
- 90-100: critical investors, top clients, board, C-suite internal
- 70-89: active clients, key partners, senior hires
- 40-69: regular vendors, mid-level contacts, networking
- 0-39: low-priority, automated, peripheral contacts

Relationship types:
- Recruitment: hiring, candidates, HR recruiting
- Client: customers, sales prospects, support relationships
- Investor: VCs, angels, board, funding
- Internal Team: colleagues, direct reports, company staff
- Vendor: suppliers, SaaS, contractors delivering services
- Networking: introductions, events, general professional network
- Strategic Partnership: BD, alliances, joint ventures

pending_followup: true if recent emails suggest an open thread needing response
Include one entry per contact index provided."""


@dataclass
class SenderProfile:
    name: str
    email: str
    frequency: int
    last_contact_days: int
    pending_followup: bool
    subjects: list[str]
    snippets: list[str]
    labels: list[str]


class RelationshipService:
    """Analyzes Gmail contacts and classifies relationship intelligence via Groq."""

    def __init__(
        self,
        gmail_service: GmailService,
        groq_client: GroqClient | None = None,
    ) -> None:
        self._gmail_service = gmail_service
        self._groq = groq_client or GroqClient()

    async def analyze_relationships(
        self,
        user: User,
        limit: int = DEFAULT_EMAIL_LIMIT,
    ) -> RelationshipResponse:
        logger.info("relationship_analysis_started", user_id=str(user.id), limit=limit)

        email_list = await self._gmail_service.fetch_latest_emails(user, limit=limit)
        connection = await self._gmail_service.get_connection_status(user)
        user_email = (connection.google_email or "").lower()

        profiles = self._group_by_sender(email_list.emails, user_email)
        if not profiles:
            logger.info("relationship_analysis_complete", user_id=str(user.id), count=0)
            return RelationshipResponse(contacts=[])

        classifications = await self._classify_with_groq(profiles)
        contacts = self._build_contacts(profiles, classifications)

        logger.info(
            "relationship_analysis_complete",
            user_id=str(user.id),
            contact_count=len(contacts),
        )
        return RelationshipResponse(contacts=contacts)

    def _group_by_sender(
        self,
        emails: list[EmailMessage],
        user_email: str,
    ) -> list[SenderProfile]:
        groups: dict[str, dict] = {}

        for email in emails:
            if set(email.labels) & EXCLUDED_LABELS:
                continue

            name, addr = self._parse_sender(email.sender or "")
            if not addr:
                continue
            if user_email and addr == user_email:
                continue

            if addr not in groups:
                groups[addr] = {
                    "name": name,
                    "email": addr,
                    "emails": [],
                }
            groups[addr]["emails"].append(email)

        profiles: list[SenderProfile] = []
        for data in groups.values():
            sender_emails: list[EmailMessage] = data["emails"]
            sender_emails.sort(
                key=lambda e: e.received_at or datetime.min.replace(tzinfo=timezone.utc),
                reverse=True,
            )
            latest = sender_emails[0]
            has_unread = any("UNREAD" in email.labels for email in sender_emails)

            profiles.append(
                SenderProfile(
                    name=data["name"],
                    email=data["email"],
                    frequency=len(sender_emails),
                    last_contact_days=self._days_since(latest.received_at),
                    pending_followup=has_unread,
                    subjects=[e.subject or "" for e in sender_emails[:3]],
                    snippets=[(e.snippet or "")[:MAX_SNIPPET_CHARS] for e in sender_emails[:3]],
                    labels=sorted({label for e in sender_emails for label in e.labels}),
                ),
            )

        profiles.sort(key=lambda p: (-p.frequency, p.last_contact_days))
        return profiles

    @staticmethod
    def _parse_sender(sender: str) -> tuple[str, str]:
        name, addr = parseaddr(sender)
        email = addr.strip().lower()
        display = name.strip() or (email.split("@")[0] if email else "Unknown")
        return display, email

    @staticmethod
    def _days_since(received_at: datetime | None) -> int:
        if received_at is None:
            return 0
        now = datetime.now(timezone.utc)
        if received_at.tzinfo is None:
            received_at = received_at.replace(tzinfo=timezone.utc)
        return max(0, (now - received_at).days)

    async def _classify_with_groq(
        self,
        profiles: list[SenderProfile],
    ) -> LLMRelationshipBatchResult:
        payload = []
        for index, profile in enumerate(profiles):
            payload.append(
                {
                    "index": index,
                    "name": profile.name,
                    "email": profile.email,
                    "communication_frequency": profile.frequency,
                    "last_contact_days": profile.last_contact_days,
                    "has_unread": profile.pending_followup,
                    "recent_subjects": profile.subjects,
                    "recent_snippets": profile.snippets,
                    "labels": profile.labels,
                },
            )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps({"senders": payload})},
        ]

        raw_response = await self._groq.chat_completion(
            messages,
            temperature=0.1,
            json_mode=True,
            max_tokens=CLASSIFICATION_MAX_TOKENS,
        )

        try:
            parsed = json.loads(raw_response)
            return LLMRelationshipBatchResult.model_validate(parsed)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.error("relationship_classification_parse_failed", error=str(exc))
            raise LLMAnalysisError(
                "Failed to parse relationship classification from Groq",
            ) from exc

    @staticmethod
    def _build_contacts(
        profiles: list[SenderProfile],
        batch: LLMRelationshipBatchResult,
    ) -> list[ContactRelationship]:
        classification_map = {item.index: item for item in batch.contacts}
        contacts: list[ContactRelationship] = []

        for index, profile in enumerate(profiles):
            classification = classification_map.get(index)
            if classification is None:
                continue

            relationship_type = classification.relationship_type
            if relationship_type not in VALID_RELATIONSHIP_TYPES:
                relationship_type = RelationshipType.NETWORKING.value

            pending = profile.pending_followup or classification.pending_followup

            contacts.append(
                ContactRelationship(
                    name=profile.name,
                    email=profile.email,
                    importance_score=classification.importance_score,
                    relationship_type=relationship_type,
                    last_contact_days=profile.last_contact_days,
                    pending_followup=pending,
                ),
            )

        contacts.sort(key=lambda c: (-c.importance_score, c.last_contact_days))
        return contacts
