# Rule-Based Interactive Terminal Assistant / Chatbot

A modular, terminal-based customer support chatbot built with Python 3 using only the standard library (`re`, `json`, `pathlib`). It loads FAQs from a JSON dataset, normalizes user input with regular expressions, handles multi-intent queries, manages conversational state, and exits cleanly on `bye`, `exit`, or `quit`.

## Features

- **JSON FAQ Dataset:** Reads greetings and FAQ pairs from `data/sample_faq.json` (with safe fallback if missing or malformed).
- **Regex & Keyword Matching:** Normalizes text (lowercase, strips punctuation/extra whitespace), removes stopwords, and scores intents using compiled regex patterns and keyword overlap.
- **Multi-Intent Recognition:** Detects and answers multiple questions in a single prompt (e.g., *"What are your hours and when will I get my certificate?"*).
- **State Management:** Tracks conversation flow across `GREETING` -> `INTENT_IDENTIFICATION` -> `RESOLUTION` -> `EXIT`.
- **Graceful Fallbacks & Commands:** Cycles through helpful fallback prompts for low-confidence queries; supports `help`, `history`, and clean exit commands (`bye`, `exit`, `quit`).
- **Zero External Dependencies:** Runs purely on Python 3 standard library.

## Project Structure

```text
Rule-Based-Terminal-Chatbot/
├── chatbot.py                 # Main interactive CLI chatbot & state machine
├── intents.py                 # Regex intent rules, keyword extraction & JSON loader
├── data/
│   └── sample_faq.json        # Greetings & FAQ dataset
├── tests/
│   └── test_chatbot.py        # Unit tests (unittest)
├── docs/
│   └── sample_output.txt      # Example terminal conversation log
├── LICENSE                    # MIT License
├── .gitignore
└── README.md
```

## How to Run

Requires **Python 3.8+**.

```bash
git clone https://github.com/<your-username>/Rule-Based-Terminal-Chatbot.git
cd Rule-Based-Terminal-Chatbot
python3 chatbot.py
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## Sample Commands

- `hello` / `good morning` — Greeting
- `What are your hours of operation?` — Business hours
- `How do I submit my internship project?` — Submission instructions
- `When will I receive my certificate?` — Certificate timeline
- `What are your hours and when will I get my certificate?` — Multi-intent query
- `help` — Show supported topics
- `history` — View session log
- `bye` / `exit` / `quit` — Exit cleanly

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
