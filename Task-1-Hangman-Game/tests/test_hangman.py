"""Unit tests for the Hangman console game."""

import random
import unittest
from art import HANGMAN_STAGES
from hangman import (
    MAX_ATTEMPTS,
    evaluate_guess,
    format_masked_word,
    is_word_solved,
    play_round,
)
from word_loader import choose_word, filter_by_difficulty, load_words


class TestWordLoader(unittest.TestCase):
    def test_load_words_returns_lowercase_alpha(self):
        words = load_words()
        self.assertGreater(len(words), 100)
        for w in words[:200]:
            self.assertTrue(w.isalpha())
            self.assertTrue(w.islower())
            self.assertGreaterEqual(len(w), 4)

    def test_fallback_when_file_missing(self):
        words = load_words(file_path="nonexistent_file_12345.txt")
        self.assertGreater(len(words), 0)

    def test_difficulty_filtering(self):
        sample = ["code", "python", "algorithm", "keyboard"]
        self.assertEqual(filter_by_difficulty(sample, "easy"), ["code"])
        self.assertEqual(filter_by_difficulty(sample, "medium"), ["python", "keyboard"])
        self.assertEqual(filter_by_difficulty(sample, "hard"), ["algorithm"])

    def test_choose_word_returns_uppercase(self):
        rng = random.Random(42)
        word = choose_word(["python", "console"], difficulty="all", rng=rng)
        self.assertIn(word, {"PYTHON", "CONSOLE"})


class TestHangmanLogic(unittest.TestCase):
    def test_art_stages_cover_all_attempts(self):
        self.assertEqual(len(HANGMAN_STAGES), MAX_ATTEMPTS + 1)

    def test_format_masked_word(self):
        self.assertEqual(format_masked_word("PYTHON", set()), "_ _ _ _ _ _")
        self.assertEqual(format_masked_word("PYTHON", {"P", "O"}), "P _ _ _ O _")
        self.assertEqual(format_masked_word("BANANA", {"A", "N"}), "_ A N A N A")

    def test_evaluate_guess_valid_and_duplicate(self):
        guessed, correct, wrong = set(), set(), set()

        status, _ = evaluate_guess("12", "PYTHON", guessed, correct, wrong)
        self.assertEqual(status, "invalid")
        self.assertEqual(len(guessed), 0)

        status, _ = evaluate_guess("p", "PYTHON", guessed, correct, wrong)
        self.assertEqual(status, "correct")
        self.assertIn("P", correct)

        status, _ = evaluate_guess("P", "PYTHON", guessed, correct, wrong)
        self.assertEqual(status, "duplicate")
        self.assertEqual(len(wrong), 0)

        status, _ = evaluate_guess("z", "PYTHON", guessed, correct, wrong)
        self.assertEqual(status, "wrong")
        self.assertIn("Z", wrong)

    def test_is_word_solved(self):
        self.assertFalse(is_word_solved("APPLE", {"A", "P", "L"}))
        self.assertTrue(is_word_solved("APPLE", {"A", "P", "L", "E"}))

    def test_play_round_win_with_duplicate_guess(self):
        inputs = iter(["p", "p", "z", "y", "t", "h", "o", "n"])
        result = play_round("PYTHON", input_fn=lambda _: next(inputs), show_hint_option=False)
        self.assertTrue(result)

    def test_play_round_loss(self):
        inputs = iter(["a", "b", "c", "d", "e", "f"])
        result = play_round("XYZQ", input_fn=lambda _: next(inputs), show_hint_option=False)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
