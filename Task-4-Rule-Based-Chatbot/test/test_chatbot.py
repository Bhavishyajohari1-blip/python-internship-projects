"""Unit tests for the Rule-Based Interactive Terminal Assistant / Chatbot."""

import unittest
from chatbot import (
    STATE_EXIT,
    STATE_INTENT_ID,
    STATE_RESOLUTION,
    RuleBasedChatbot,
    run_cli,
)
from intents import extract_keywords, load_faq_dataset, normalize_text


class TestIntentHelpers(unittest.TestCase):
    def test_load_faq_dataset(self):
        data = load_faq_dataset()
        self.assertIn("greetings", data)
        self.assertIn("faqs", data)
        self.assertGreaterEqual(len(data["greetings"]), 1)
        self.assertGreaterEqual(len(data["faqs"]), 3)

    def test_load_missing_dataset_falls_back(self):
        data = load_faq_dataset("missing_file_xyz.json")
        self.assertEqual(data, {"greetings": [], "faqs": []})

    def test_normalize_and_extract_keywords(self):
        self.assertEqual(normalize_text("  Hello!!!   World? "), "hello world")
        kws = extract_keywords("What are your hours of operation?")
        self.assertIn("hours", kws)
        self.assertIn("operation", kws)
        self.assertNotIn("what", kws)


class TestRuleBasedChatbot(unittest.TestCase):
    def setUp(self):
        self.bot = RuleBasedChatbot()

    def test_greeting_intent(self):
        res = self.bot.get_response("Good morning")
        self.assertIn("greeting", res["intents"])
        self.assertEqual(res["state"], STATE_RESOLUTION)
        self.assertFalse(res["should_exit"])

    def test_hours_intent(self):
        res = self.bot.get_response("What are your hours of operation?")
        self.assertIn("hours", res["intents"])
        self.assertIn("9:00 AM to 6:00 PM IST", res["reply"])

    def test_submission_intent(self):
        res = self.bot.get_response("How do I submit my internship project?")
        self.assertIn("submission", res["intents"])
        self.assertIn("GitHub", res["reply"])

    def test_certificate_intent(self):
        res = self.bot.get_response("When will I receive my certificate?")
        self.assertIn("certificate", res["intents"])
        self.assertIn("3-5 business days", res["reply"])

    def test_multi_intent_query(self):
        res = self.bot.get_response(
            "What are your business hours and when will I get my certificate?"
        )
        self.assertIn("hours", res["intents"])
        self.assertIn("certificate", res["intents"])
        self.assertIn("multiple questions", res["reply"].lower())

    def test_fallback_for_unknown_query(self):
        res = self.bot.get_response("Tell me about quantum astrophysics on Mars")
        self.assertEqual(res["intents"], ["fallback"])
        self.assertEqual(res["confidence"], 0.0)
        self.assertEqual(res["state"], STATE_INTENT_ID)

    def test_empty_input_handling(self):
        res = self.bot.get_response("   ")
        self.assertEqual(res["intents"], [])
        self.assertFalse(res["should_exit"])

    def test_exit_commands(self):
        for cmd in ("bye", "exit", "quit"):
            bot = RuleBasedChatbot()
            res = bot.get_response(cmd)
            self.assertEqual(res["intents"], ["exit"])
            self.assertEqual(res["state"], STATE_EXIT)
            self.assertTrue(res["should_exit"])

    def test_cli_loop_runs_and_exits(self):
        inputs = iter(["hello", "what are your hours?", "bye"])
        outputs = []
        run_cli(input_fn=lambda _: next(inputs), output_fn=outputs.append)
        joined = "\n".join(outputs)
        self.assertIn("9:00 AM to 6:00 PM IST", joined)
        self.assertIn("STATE=EXIT", joined.upper())


if __name__ == "__main__":
    unittest.main()
