"""Utilities for loading and filtering secret words for Hangman."""

from pathlib import Path
import random

DEFAULT_WORD_FILE = Path(__file__).resolve().parent / "data" / "google-10000-english-no-swears.txt"

FALLBACK_WORDS = [
    "python",
    "hangman",
    "console",
    "keyboard",
    "algorithm",
    "variable",
    "function",
    "terminal",
    "developer",
    "challenge",
    "mystery",
    "adventure",
    "puzzle",
    "science",
    "network",
]

DIFFICULTY_RANGES = {
    "easy": (4, 5),
    "medium": (6, 8),
    "hard": (9, 25),
    "all": (4, 25),
}


def load_words(file_path=None, min_length=4):
    """Load lowercase alphabetic words from the word list file.

    Falls back to a built-in list if the file is missing or unreadable.
    """
    path = Path(file_path) if file_path else DEFAULT_WORD_FILE
    words = []

    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as f:
                for line in f:
                    word = line.strip().lower()
                    if word.isalpha() and len(word) >= min_length:
                        words.append(word)
        except OSError:
            words = []

    if not words:
        return [w for w in FALLBACK_WORDS if len(w) >= min_length]

    # Preserve uniqueness while keeping deterministic loading order
    return list(dict.fromkeys(words))


def filter_by_difficulty(words, difficulty="all"):
    """Filter words by length based on chosen difficulty level."""
    key = difficulty.strip().lower()
    min_len, max_len = DIFFICULTY_RANGES.get(key, DIFFICULTY_RANGES["all"])
    filtered = [w for w in words if min_len <= len(w) <= max_len]
    return filtered if filtered else words


def choose_word(words, difficulty="all", rng=None):
    """Select a random uppercase secret word matching the difficulty."""
    pool = filter_by_difficulty(words, difficulty)
    chooser = rng.choice if rng is not None else random.choice
    return chooser(pool).upper()
