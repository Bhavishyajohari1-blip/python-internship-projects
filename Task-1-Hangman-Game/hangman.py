#!/usr/bin/env python3
"""Hangman Word Guessing Game (Console).

A modular terminal-based Hangman game where players guess a hidden word
letter by letter within 6 incorrect attempts.
"""

import os
import random
from art import DEFEAT_BANNER, HANGMAN_STAGES, TITLE_BANNER, VICTORY_BANNER
from word_loader import DIFFICULTY_RANGES, choose_word, load_words

MAX_ATTEMPTS = 6


def clear_screen():
    """Clear the terminal screen if running interactively."""
    if os.environ.get("TERM") and not os.environ.get("NO_CLEAR"):
        os.system("cls" if os.name == "nt" else "clear")


def format_masked_word(secret_word, correct_guesses):
    """Return the spaced masked representation of the secret word.

    Example: ('FASHION', {'A', 'H', 'O', 'N'}) -> '_ A _ H _ O N'
    """
    return " ".join(ch if ch in correct_guesses else "_" for ch in secret_word)


def evaluate_guess(guess, secret_word, guessed_letters, correct_guesses, wrong_guesses):
    """Process a single player guess and return a (status, message) tuple.

    Status values:
      - 'invalid'   : input is not a single alphabetic character
      - 'duplicate' : letter was already guessed (no penalty)
      - 'correct'   : letter is in the secret word
      - 'wrong'     : letter is not in the secret word (adds a mistake)
    """
    letter = guess.strip().upper()

    if len(letter) != 1 or not letter.isalpha():
        return "invalid", "Please enter a single letter (A-Z)."

    if letter in guessed_letters:
        return "duplicate", f"You already guessed '{letter}'. No attempt lost!"

    guessed_letters.add(letter)

    if letter in secret_word:
        correct_guesses.add(letter)
        return "correct", f"Nice! '{letter}' is in the word."

    wrong_guesses.add(letter)
    return "wrong", f"Nope, '{letter}' is not in the word."


def is_word_solved(secret_word, correct_guesses):
    """Return True if every unique letter in secret_word has been guessed."""
    return set(secret_word).issubset(correct_guesses)


def render_game_state(secret_word, correct_guesses, wrong_guesses, attempts_left, status_msg=""):
    """Display the current gallows stage, masked word, and guess history."""
    stage_index = min(MAX_ATTEMPTS - attempts_left, len(HANGMAN_STAGES) - 1)
    print(HANGMAN_STAGES[stage_index])
    print()
    print(f"Word:           {format_masked_word(secret_word, correct_guesses)}")
    print(f"Attempts left:  {attempts_left}/{MAX_ATTEMPTS}")

    wrong_display = " ".join(sorted(wrong_guesses)) if wrong_guesses else "None"
    right_display = " ".join(sorted(correct_guesses)) if correct_guesses else "None"
    print(f"Correct:        {right_display}")
    print(f"Wrong:          {wrong_display}")

    if status_msg:
        print(f"\n> {status_msg}")
    print("-" * 46)


def select_difficulty(input_fn=input):
    """Prompt the user to pick a word-length difficulty level."""
    print("Choose difficulty:")
    print("  1. Easy   (4-5 letters)")
    print("  2. Medium (6-8 letters)")
    print("  3. Hard   (9+ letters)")
    print("  4. All    (any 4+ letter word)")

    mapping = {
        "1": "easy",
        "easy": "easy",
        "2": "medium",
        "medium": "medium",
        "3": "hard",
        "hard": "hard",
        "4": "all",
        "all": "all",
        "": "all",
    }

    while True:
        choice = input_fn("Enter choice [1-4, default 4]: ").strip().lower()
        if choice in mapping:
            return mapping[choice]
        print("Invalid option. Please enter 1, 2, 3, or 4.")


def play_round(secret_word, input_fn=input, show_hint_option=True):
    """Run one complete round of Hangman. Returns True for win, False for loss."""
    guessed_letters = set()
    correct_guesses = set()
    wrong_guesses = set()
    attempts_left = MAX_ATTEMPTS
    status_msg = "Type a letter to guess. Type 'hint' for 1 letter (-1 attempt) or 'quit' to exit."

    while attempts_left > 0 and not is_word_solved(secret_word, correct_guesses):
        print()
        render_game_state(secret_word, correct_guesses, wrong_guesses, attempts_left, status_msg)
        raw = input_fn("Your guess: ").strip().lower()

        if raw == "quit":
            print(f"\nGame exited. The word was: {secret_word}")
            return None

        if show_hint_option and raw == "hint":
            remaining = [ch for ch in set(secret_word) if ch not in correct_guesses]
            if not remaining:
                status_msg = "No letters left to reveal!"
                continue
            if attempts_left <= 1:
                status_msg = "Too risky for a hint with only 1 attempt left!"
                continue
            revealed = random.choice(remaining)
            guessed_letters.add(revealed)
            correct_guesses.add(revealed)
            attempts_left -= 1
            status_msg = f"Hint used (-1 attempt): revealed '{revealed}'!"
            continue

        status, msg = evaluate_guess(
            raw, secret_word, guessed_letters, correct_guesses, wrong_guesses
        )
        status_msg = msg
        if status == "wrong":
            attempts_left -= 1

    print()
    render_game_state(secret_word, correct_guesses, wrong_guesses, attempts_left, "")

    if is_word_solved(secret_word, correct_guesses):
        print(VICTORY_BANNER)
        print(f"You guessed the word '{secret_word}' with {attempts_left} attempt(s) to spare!")
        return True

    print(DEFEAT_BANNER)
    print(f"Out of attempts! The secret word was: {secret_word}")
    return False


def main():
    """Main entry point with replay loop and session scoreboard."""
    words = load_words()
    wins = 0
    losses = 0

    print(TITLE_BANNER)
    print(f"Loaded {len(words):,} English words. You have {MAX_ATTEMPTS} wrong attempts per round.\n")

    difficulty = select_difficulty()

    while True:
        secret_word = choose_word(words, difficulty=difficulty)
        result = play_round(secret_word)

        if result is None:
            break
        if result:
            wins += 1
        else:
            losses += 1

        print(f"\nScoreboard -> Wins: {wins} | Losses: {losses}")
        again = input("\nPlay again? (y/n) [or type 'd' to change difficulty]: ").strip().lower()
        if again == "d":
            difficulty = select_difficulty()
        elif again not in ("y", "yes"):
            print("\nThanks for playing Hangman!")
            break


if __name__ == "__main__":
    main()
