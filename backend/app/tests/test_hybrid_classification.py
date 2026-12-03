
import json
import unittest
from unittest.mock import MagicMock, patch

from app.services.ai_root_cause import analyze_with_ai


class TestHybridClassification(unittest.TestCase):

    def mock_ollama_response(self, category):
        response_data = {
            "response": json.dumps({
                "category": category,
                "probable_cause": "Possible incident cause",
                "recommendations": [
                    "Check application logs",
                    "Inspect system configuration",
                    "Verify service availability",
                ],
            })
        }

        response = MagicMock()
        response.read.return_value = json.dumps(
            response_data
        ).encode("utf-8")

        connection = MagicMock()
        connection.__enter__.return_value = response
        connection.__exit__.return_value = False

        return connection

    @patch("app.services.ai_root_cause.urlopen")
    @patch("app.services.ai_root_cause.analyze_root_cause")
    def test_unknown_rule_accepts_ai(
        self, mock_rules, mock_urlopen
    ):
        mock_rules.return_value = {
            "category": "Unknown",
            "probable_cause": "Insufficient evidence",
            "confidence": "insufficient_evidence",
            "recommendations": [],
            "matched_patterns": [],
        }

        mock_urlopen.return_value = (
            self.mock_ollama_response("Memory")
        )

        result = analyze_with_ai(
            "JVM heap exhausted",
            "Memory allocation failed",
        )

        self.assertEqual(result["category"], "Memory")
        self.assertEqual(
            result["confidence"],
            "ai_generated_unverified",
        )

    @patch("app.services.ai_root_cause.urlopen")
    @patch("app.services.ai_root_cause.analyze_root_cause")
    def test_known_rule_conflict_uses_fallback(
        self, mock_rules, mock_urlopen
    ):
        mock_rules.return_value = {
            "category": "Database",
            "probable_cause": "Database connection issue",
            "confidence": "rule_match",
            "recommendations": [],
            "matched_patterns": [],
        }

        mock_urlopen.return_value = (
            self.mock_ollama_response("Network")
        )

        result = analyze_with_ai(
            "Database connection error",
            "SQL connection failed",
        )

        self.assertEqual(result["category"], "Database")
        self.assertEqual(
            result["confidence"],
            "rule_match",
        )

    
    @patch("app.services.ai_root_cause.urlopen")
    @patch("app.services.ai_root_cause.analyze_root_cause")
    def test_unsupported_category_uses_fallback(
        self, mock_rules, mock_urlopen
    ):
        mock_rules.return_value = {
            "category": "Unknown",
            "probable_cause": "Insufficient evidence",
            "confidence": "insufficient_evidence",
            "recommendations": [],
            "matched_patterns": [],
        }

        mock_urlopen.return_value = (
            self.mock_ollama_response("Storage")
        )

        result = analyze_with_ai(
            "Unrecognized infrastructure issue",
            "An unspecified service failed",
        )

        self.assertEqual(result["category"], "Unknown")
        self.assertEqual(
            result["confidence"],
            "insufficient_evidence",
        )



if __name__ == "__main__":
    unittest.main()
