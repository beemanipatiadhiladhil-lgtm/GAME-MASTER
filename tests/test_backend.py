import unittest
from unittest.mock import Mock, patch

import backend
import db


class BackendTests(unittest.TestCase):
    def setUp(self) -> None:
        self.database = Mock()
        self.database.get_adventure.return_value = {
            "adventure_id": "adventure-1",
            "title": "Test Adventure",
            "status": "open",
            "game_state": {"clue": "brass compass"},
        }
        self.database.get_messages.return_value = [
            {"role": "assistant", "content": "The compass points north."}
        ]
        self.chunk = {
            "document": "Game World Guide",
            "source": "game_world_guide.pdf",
            "chunk_index": 2,
            "pages": [3],
            "page_start": 3,
            "page_end": 3,
            "word_count": 5,
            "text": "brass compass ancient map",
        }

    def test_submit_message_saves_turn_and_returns_source_reference(self) -> None:
        with (
            patch.object(backend, "_get_database", return_value=self.database),
            patch.object(
                backend.ai,
                "load_game_documents",
                return_value=[self.chunk],
            ),
            patch.object(backend.ai, "ask_gemini", return_value="The compass points north."),
        ):
            result = backend.submit_message(
                "adventure-1",
                "  I inspect the brass compass.  ",
            )

        self.database.add_message_pair.assert_called_once_with(
            "adventure-1",
            "I inspect the brass compass.",
            "The compass points north.",
        )
        self.assertEqual(result["user_message"]["content"], "I inspect the brass compass.")
        self.assertEqual(result["sources"], [
            {
                "document": "Game World Guide",
                "reference": "page 3, chunk 2",
            }
        ])

    def test_ai_failure_does_not_save_a_turn(self) -> None:
        with (
            patch.object(backend, "_get_database", return_value=self.database),
            patch.object(
                backend.ai,
                "load_game_documents",
                return_value=[self.chunk],
            ),
            patch.object(backend.ai, "ask_gemini", side_effect=RuntimeError("AI unavailable")),
        ):
            with self.assertRaisesRegex(RuntimeError, "AI unavailable"):
                backend.submit_message("adventure-1", "I inspect the brass compass.")

        self.database.add_message_pair.assert_not_called()

    def test_empty_message_is_rejected_before_io(self) -> None:
        with (
            patch.object(backend, "_get_database") as get_database,
            patch.object(backend.ai, "load_game_documents") as load_documents,
            patch.object(backend.ai, "ask_gemini") as ask_gemini,
        ):
            with self.assertRaisesRegex(ValueError, "Message cannot be empty"):
                backend.submit_message("adventure-1", "   ")

        get_database.assert_not_called()
        load_documents.assert_not_called()
        ask_gemini.assert_not_called()

    def test_load_adventure_returns_saved_state_and_history(self) -> None:
        self.database.get_messages.return_value = [
            {"role": "assistant", "content": "Opening"},
            {"role": "user", "content": "I look around."},
        ]

        with patch.object(backend, "_get_database", return_value=self.database):
            loaded = backend.load_adventure("adventure-1")

        self.assertEqual(loaded["game_state"], {"clue": "brass compass"})
        self.assertEqual(
            [message["content"] for message in loaded["messages"]],
            ["Opening", "I look around."],
        )

    def test_resolve_action_difficulty_one_always_succeeds(self) -> None:
        with patch.object(backend.random, "randint", return_value=1) as randint:
            result = backend.resolve_action("  Cross the bridge  ", 1)

        randint.assert_called_once_with(1, 20)
        self.assertEqual(result["roll"], 1)
        self.assertEqual(result["difficulty"], 1)
        self.assertTrue(result["success"])
        self.assertIn("Success", result["result"])

    def test_resolve_action_difficulty_twenty_needs_maximum_roll(self) -> None:
        with patch.object(backend.random, "randint", return_value=19):
            failure = backend.resolve_action("Defeat the guardian", 20)
        with patch.object(backend.random, "randint", return_value=20):
            success = backend.resolve_action("Defeat the guardian", 20)

        self.assertFalse(failure["success"])
        self.assertIn("Failure", failure["result"])
        self.assertTrue(success["success"])
        self.assertIn("Success", success["result"])

    def test_resolve_action_rejects_invalid_action(self) -> None:
        for action in ("", "   ", "x" * 301, None, 123):
            with self.subTest(action=action):
                with self.assertRaises(ValueError):
                    backend.resolve_action(action, 10)

    def test_resolve_action_rejects_invalid_difficulty(self) -> None:
        for difficulty in (0, 21, 10.5, "10", True, None):
            with self.subTest(difficulty=difficulty):
                with self.assertRaises(ValueError):
                    backend.resolve_action("Open the door", difficulty)

    def test_database_failure_is_a_safe_domain_error(self) -> None:
        missing_directory = r"C:\MASTER GAME\missing_directory\game.db"
        with self.assertRaisesRegex(
            db.DatabaseOperationError,
            "Database operation failed",
        ):
            db.create_adventure(
                "adventure-1",
                "Test",
                "open",
                {},
                db_path=missing_directory,
            )

    def test_submit_message_returns_actual_tool_result(self) -> None:
        tool_result = {
            "roll": 15,
            "difficulty": 12,
            "success": True,
            "result": "Success: the action meets difficulty 12.",
        }

        def mock_ai_reply(*args, **kwargs):
            kwargs["on_tool_result"](tool_result)
            return "Roll 15 against difficulty 12. The jump succeeds."

        with (
            patch.object(backend, "_get_database", return_value=self.database),
            patch.object(
                backend.ai,
                "load_game_documents",
                return_value=[self.chunk],
            ),
            patch.object(
                backend.ai,
                "ask_gemini",
                side_effect=mock_ai_reply,
            ),
        ):
            result = backend.submit_message(
                "adventure-1",
                "I jump across the gap.",
            )

        self.assertEqual(result["tool_result"], tool_result)
        self.database.add_message_pair.assert_called_once()


if __name__ == "__main__":
    unittest.main()
