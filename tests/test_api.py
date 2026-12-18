import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import ai
import backend
import db
from api import app


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_create_adventure_reuses_backend(self) -> None:
        result = {
            "adventure_id": "adventure-1",
            "title": "The Lantern Vault",
            "status": "open",
            "game_state": {},
            "opening_message": "The lantern awaits.",
        }
        with patch.object(backend, "create_adventure", return_value=result) as create:
            response = self.client.post(
                "/api/adventures",
                json={"title": "The Lantern Vault"},
            )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), result)
        create.assert_called_once_with("The Lantern Vault")

    def test_create_adventure_rejects_invalid_title(self) -> None:
        with patch.object(backend, "create_adventure") as create:
            response = self.client.post(
                "/api/adventures",
                json={"title": "x" * 81},
            )

        self.assertEqual(response.status_code, 422)
        create.assert_not_called()

    def test_send_message_reuses_backend(self) -> None:
        result = {
            "adventure_id": "adventure-1",
            "user_message": {"role": "user", "content": "I inspect the compass."},
            "assistant_message": {"role": "assistant", "content": "The compass points north."},
            "tool_result": None,
            "sources": [],
        }
        with patch.object(backend, "submit_message", return_value=result) as submit:
            response = self.client.post(
                "/api/adventures/adventure-1/messages",
                json={"message": "I inspect the compass."},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), result)
        submit.assert_called_once_with("adventure-1", "I inspect the compass.")

    def test_send_message_rejects_empty_message(self) -> None:
        with patch.object(
            backend,
            "submit_message",
            side_effect=ValueError("Message cannot be empty."),
        ) as submit:
            response = self.client.post(
                "/api/adventures/adventure-1/messages",
                json={"message": "   "},
            )

        self.assertEqual(response.status_code, 422)
        submit.assert_called_once_with("adventure-1", "   ")

    def test_unknown_adventure_returns_404(self) -> None:
        with patch.object(
            backend,
            "load_adventure",
            side_effect=backend.AdventureNotFoundError("Adventure not found."),
        ):
            response = self.client.get("/api/adventures/missing/messages")

        self.assertEqual(response.status_code, 404)
        self.assertIn("Adventure not found", response.json()["detail"])

    def test_ai_configuration_error_returns_503(self) -> None:
        with patch.object(
            backend,
            "create_adventure",
            side_effect=ai.AIConfigurationError("GEMINI_API_KEY is missing."),
        ):
            response = self.client.post("/api/adventures", json={"title": "Vault"})

        self.assertEqual(response.status_code, 503)
        self.assertIn("GEMINI_API_KEY", response.json()["detail"])

    def test_missing_document_error_returns_503(self) -> None:
        with patch.object(
            backend,
            "create_adventure",
            side_effect=ai.KnowledgeDocumentError(
                "Missing approved game PDFs: game_rules.pdf"
            ),
        ):
            response = self.client.post("/api/adventures", json={"title": "Vault"})

        self.assertEqual(response.status_code, 503)
        self.assertIn("game_rules.pdf", response.json()["detail"])

    def test_database_error_returns_safe_500(self) -> None:
        with patch.object(
            backend,
            "load_adventure",
            side_effect=db.DatabaseOperationError("Database operation failed."),
        ):
            response = self.client.get(
                "/api/adventures/adventure-1/messages"
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"], "Database operation failed.")


if __name__ == "__main__":
    unittest.main()
