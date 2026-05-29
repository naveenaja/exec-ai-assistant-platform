"""Async Gmail API helper using the Gmail REST API."""

import base64
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import httpx

from app.core.exceptions import GmailAPIError
from app.schemas.gmail import EmailMessage

GMAIL_API_BASE = "https://gmail.googleapis.com/gmail/v1/users/me"
METADATA_HEADERS = ("From", "Subject", "Date")


class GmailAPIClient:
    """Thin async wrapper around Gmail REST endpoints."""

    def __init__(self, access_token: str) -> None:
        self._headers = {"Authorization": f"Bearer {access_token}"}

    async def list_message_ids(self, max_results: int = 10) -> list[str]:
        params = {"maxResults": max_results}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{GMAIL_API_BASE}/messages",
                headers=self._headers,
                params=params,
            )

        if response.status_code >= 400:
            raise GmailAPIError(f"Failed to list messages: {response.text}")

        data = response.json()
        messages = data.get("messages", [])
        return [str(message["id"]) for message in messages if message.get("id")]

    async def get_message(self, message_id: str) -> EmailMessage:
        params = {
            "format": "metadata",
            "metadataHeaders": list(METADATA_HEADERS),
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{GMAIL_API_BASE}/messages/{message_id}",
                headers=self._headers,
                params=params,
            )

        if response.status_code >= 400:
            raise GmailAPIError(f"Failed to fetch message {message_id}: {response.text}")

        return self._parse_message(response.json())

    async def get_message_with_body(self, message_id: str) -> EmailMessage:
        params = {"format": "full"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{GMAIL_API_BASE}/messages/{message_id}",
                headers=self._headers,
                params=params,
            )

        if response.status_code == 404:
            raise GmailAPIError(f"Email not found: {message_id}")
        if response.status_code >= 400:
            raise GmailAPIError(f"Failed to fetch message {message_id}: {response.text}")

        data = response.json()
        email = self._parse_message(data)
        body = self._extract_body(data.get("payload", {}))
        return email.model_copy(update={"body": body or email.snippet})

    async def fetch_latest_emails(self, limit: int = 10) -> list[EmailMessage]:
        message_ids = await self.list_message_ids(max_results=limit)
        emails: list[EmailMessage] = []
        for message_id in message_ids:
            emails.append(await self.get_message(message_id))
        return emails

    @staticmethod
    def _parse_message(data: dict[str, Any]) -> EmailMessage:
        headers = {
            header.get("name", "").lower(): header.get("value")
            for header in data.get("payload", {}).get("headers", [])
        }

        received_at = None
        date_header = headers.get("date")
        if date_header:
            try:
                received_at = parsedate_to_datetime(date_header)
                if received_at.tzinfo is None:
                    received_at = received_at.replace(tzinfo=timezone.utc)
            except (TypeError, ValueError):
                received_at = None

        internal_date = data.get("internalDate")
        if received_at is None and internal_date is not None:
            received_at = datetime.fromtimestamp(int(internal_date) / 1000, tz=timezone.utc)

        return EmailMessage(
            id=str(data.get("id", "")),
            thread_id=str(data.get("threadId", "")),
            subject=headers.get("subject"),
            sender=headers.get("from"),
            snippet=data.get("snippet"),
            received_at=received_at,
            labels=[str(label) for label in data.get("labelIds", [])],
        )

    @staticmethod
    def _decode_body_data(data: str) -> str:
        padded = data + "=" * (-len(data) % 4)
        return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")

    @classmethod
    def _extract_body(cls, payload: dict[str, Any]) -> str:
        body_data = payload.get("body", {}).get("data")
        if body_data:
            return cls._decode_body_data(body_data)

        parts = payload.get("parts", [])
        for part in parts:
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                return cls._decode_body_data(part["body"]["data"])

        for part in parts:
            if part.get("parts"):
                nested = cls._extract_body(part)
                if nested:
                    return nested

        for part in parts:
            if part.get("mimeType") == "text/html" and part.get("body", {}).get("data"):
                return cls._decode_body_data(part["body"]["data"])

        return ""
