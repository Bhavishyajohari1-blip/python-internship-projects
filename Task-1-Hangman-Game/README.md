# Hangman Word Guessing Game (Console)

A terminal-based Hangman game built in Python 3 using only the standard library. Guess the hidden word letter by letter before running out of 6 attempts, with live ASCII gallows art, duplicate-guess protection, difficulty selection, and clean victory/defeat screens.

## Features

- **10,000-word dictionary:** Loads words from `data/google-10000-english-no-swears.txt` (with a built-in fallback list if the file is missing).
- **ASCII Gallows Art:** 7 visual stages updating on every wrong guess.
- **Duplicate Protection:** Re-guessing a letter warns you without deducting an attempt.
- **Difficulty Levels:** Choose Easy (4–5 letters), Medium (6–8), Hard (9+), or All words.
- **Optional Hint:** Type `hint` during a round to reveal one letter (costs 1 attempt, disabled when only 1 attempt remains).
- **Scoreboard & Replay:** Tracks wins and losses across rounds.
- **Zero External Dependencies:** Runs purely on Python 3 standard library (`random`, `os`, `pathlib`).

## Project Structure

```text
Hangman-Word-Guessing-Game/
├── hangman.py                               # Main executable console game
├── art.py                                   # ASCII gallows stages & banners
├── word_loader.py                           # Word loading & difficulty filtering
├── data/
│   └── google-10000-english-no-swears.txt   # English word list
├── tests/
│   └── test_hangman.py                      # Unit tests (unittest)
├── docs/
│   └── sample_output.txt                    # Example terminal gameplay output
├── LICENSE                                  # MIT License
├── .gitignore
└── README.md
```

## How to Run

Make sure you have **Python 3.8+** installed.

```bash
# Clone the repo
git clone https://github.com/<your-username>/Hangman-Word-Guessing-Game.git
cd Hangman-Word-Guessing-Game

# Start the game
python3 hangman.py
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
