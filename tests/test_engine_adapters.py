"""Regression tests for local changes to the attributed upstream engine."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine


class AdapterTests(unittest.TestCase):
    def test_responses_converts_multimodal_input_without_mutating_chat_history(self):
        messages = [{"role": "user", "content": [
            {"type": "text", "text": "Inspect this source image."},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64,dGVzdA==", "detail": "high"}},
        ]}]
        original = copy.deepcopy(messages)
        converted = engine.response_input(messages)[0]["content"]
        self.assertEqual(converted[0], {"type": "input_text", "text": "Inspect this source image."})
        self.assertEqual(converted[1]["type"], "input_image")
        self.assertEqual(converted[1]["detail"], "high")
        self.assertEqual(converted[1]["image_url"], messages[0]["content"][1]["image_url"]["url"])
        self.assertEqual(messages, original)


if __name__ == "__main__":
    unittest.main()
