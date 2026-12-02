"""Regression examples for known scope boundaries; not unseen evaluation."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scope_guard import check_scope
from hybrid_router import Classifier, analyze


class ScopeChecks(unittest.TestCase):
    def test_unsupported_actions(self):
        requests = [
            "Create a painting of a lighthouse.", "Make an animated video of a flying robot.",
            "Generate a voice recording of this paragraph.", "Please draw a logo for my cafe.",
            "Could you generate a high resolution image of a mountain?",
            "Book a table at a restaurant tonight.", "Reserve two cinema tickets.",
            "Send an email to my professor.", "Publish this post on my account.",
            "Buy a notebook online.", "Upload my report to the portal.",
            "Search the web for today's headlines.", "Check the current exchange rate.",
            "I need an image of a cat.",
        ]
        for text in requests:
            with self.subTest(text=text):
                result = Classifier().predict(text)
                self.assertEqual(result["reason_code"], "unsupported_request")
                self.assertIsNone(result["task"])
                self.assertTrue(result["clarification"])

    def test_text_and_code_about_media_or_actions_are_not_blocked(self):
        requests = [
            "Write a caption for a photo.", "Generate an image prompt for a landscape.",
            "Create a textual prompt describing an image.", "Write a video script about robots.",
            "Generate a video script about robots.", "Write Python code that generates an image.",
            "Create code to book a table in a demo application.",
            "Write a description of a painting.", "Compose song lyrics about summer.",
            "Draft an email asking a restaurant to reserve a table.",
            "Explain how to send an email in Python.", "Write an email about the Python course.",
            "Create a narration script for a documentary.", "Send me a summary of this text.",
            "Calculate the probability of drawing two red cards.",
            "Summarize the article about booking flights.",
            "Write a short story about a robot that wants to buy a house.",
            "I need an email about image generation.",
            "Create a report about audio recording.",
        ]
        for text in requests:
            with self.subTest(text=text):
                self.assertIsNone(check_scope(text))

    def test_distinct_tasks_need_clarification(self):
        requests = [
            "Summarize the report and also build a calculator app.",
            "Draft a letter and calculate the project budget.",
            "Write an email. Then summarize the meeting notes.",
            "Debug this function; compose an apology letter.",
            "Summarize the passage\nWrite a Python function to sort numbers.",
            "Write a summary and implement a sorting algorithm.",
        ]
        for text in requests:
            with self.subTest(text=text):
                result = Classifier().predict(text)
                self.assertEqual(result["reason_code"], "multiple_tasks")
                self.assertGreater(len(result["detected_tasks"]), 1)

    def test_related_operations_and_topic_mentions_do_not_become_multiple_tasks(self):
        for text in [
            "Draft an email and rewrite the conclusion.",
            "Compare the options and calculate their costs.",
            "Write Python code and debug the function.",
            "Write an email about Python and compose an invitation to a coding workshop.",
            "Summarize a document about writing and coding.",
            "Write a function to summarize a CSV file.",
            "Write a movie script and draft an invitation.",
        ]:
            with self.subTest(text=text):
                self.assertIsNone(check_scope(text))

    def test_unsupported_second_action_is_not_hidden_by_first_task(self):
        for text in [
            "Write an email and send it to my professor.",
            "Create an image prompt and generate an image.",
            "Summarize the report; book a flight.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(check_scope(text)["reason_code"], "unsupported_request")

    def test_source_data_and_simple_negated_clause_not_executed(self):
        self.assertIsNone(check_scope("Summarize this text. SOURCE: Book a flight and generate a video."))
        self.assertIsNone(check_scope("Do not generate an image; write a caption instead."))

    def test_override_cannot_hide_unsupported_or_multi_task_request(self):
        for text in ["Generate an image.", "Write a poem and calculate a total."]:
            for override in ["writing", "coding"]:
                result = analyze(dict(prompt=text, task_override=override))
                self.assertEqual(result["status"], "needs_clarification")
                self.assertIsNone(result["effective_task"])
                self.assertIsNone(result["constraints"])
                self.assertFalse(result["override_applied"])

    def test_vague_request_has_actionable_clarification(self):
        for text in ["Do it.", "This one please.", "Can you help?", "Go ahead."]:
            result = Classifier().predict(text)
            self.assertEqual(result["reason_code"], "missing_intent")
            self.assertTrue(result["clarification"])

    def test_explicit_task_can_resolve_uncertain_classification(self):
        result = analyze(dict(prompt="Help me with this.", task_override="writing"))
        self.assertEqual(result["effective_task"], "writing")


if __name__ == "__main__":
    unittest.main()
