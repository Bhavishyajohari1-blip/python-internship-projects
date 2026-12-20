"""Intent definitions, regex rules, and FAQ dataset loading for the chatbot."""

import json
import re
from pathlib import Path

DEFAULT_FAQ_FILE = Path(__file__).resolve().parent / "data" / "sample_faq.json"

# Stopwords ignored during keyword-overlap FAQ matching
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "i", "me", "my", "you", "your", "we", "our", "it", "this", "that",
    "to", "of", "in", "on", "for", "with", "at", "by", "from", "about",
    "can", "could", "will", "would", "should", "what", "when", "where",
    "how", "why", "who", "please", "tell", "know", "need", "want"
}

# Built-in rule-based intents with regex patterns and keyword hints
INTENT_RULES = {
    "greeting": {
        "patterns": [
            r"\b(hello|hi|hey|greetings|howdy|namaste)\b",
            r"\bgood\s+(morning|afternoon|evening)\b",
        ],
        "keywords": ["hello", "hi", "hey", "morning", "afternoon", "evening"],
        "response": "Hello! I'm your support assistant. Ask me about business hours, project submission, certificates, or type 'help' to see what I can do.",
    },
    "hours": {
        "patterns": [
            r"\b(hours|timing|timings|schedule|open|close|operating|operation)\b",
            r"\bwhen\s+are\s+you\s+open\b",
            r"\bworking\s+hours\b",
        ],
        "keywords": ["hours", "operation", "open", "close", "timing", "timings", "business", "ist"],
        "response": "We operate Monday through Friday from 9:00 AM to 6:00 PM IST.",
    },
    "submission": {
        "patterns": [
            r"\b(submit|submission|upload|turn\s+in|hand\s+in)\b",
            r"\b(github|repo|repository|workspace)\b",
            r"\binternship\s+project\b",
        ],
        "keywords": ["submit", "submission", "project", "internship", "github", "repository", "workspace", "link"],
        "response": "You can submit your public GitHub repository link through your Student Workspace.",
    },
    "certificate": {
        "patterns": [
            r"\b(certificate|certificates|certification|credential)\b",
            r"\bwhen\s+will\s+i\s+(get|receive)\b.*\bcertificate\b",
            r"\bcode\s+review\b",
        ],
        "keywords": ["certificate", "certificates", "receive", "issued", "review", "days", "badge"],
        "response": "Certificates are reviewed and issued within 3-5 business days after your code review.",
    },
    "help": {
        "patterns": [
            r"\b(help|options|menu|commands|what\s+can\s+you\s+do|topics)\b",
        ],
        "keywords": ["help", "options", "menu", "commands", "topics"],
        "response": (
            "Here are topics I can help with:\n"
            "  - Business hours (e.g., 'What are your hours?')\n"
            "  - Project submission (e.g., 'How do I submit my project?')\n"
            "  - Certificates (e.g., 'When will I get my certificate?')\n"
            "  - Product FAQs (loaded from data/sample_faq.json)\n"
            "  - Type 'history' to view this session's log, or 'bye'/'exit'/'quit' to leave."
        ),
    },
    "thanks": {
        "patterns": [
            r"\b(thanks|thank\s+you|thx|appreciate|awesome|great)\b",
        ],
        "keywords": ["thanks", "thank", "appreciate"],
        "response": "You're welcome! Let me know if there's anything else I can help you with.",
    },
    "exit": {
        "patterns": [
            r"^\s*(bye|exit|quit|goodbye|see\s+ya)\s*[!.?]*$",
        ],
        "keywords": ["bye", "exit", "quit", "goodbye"],
        "response": "Thanks for chatting! Have a great day.",
    },
}

FALLBACK_RESPONSES = [
    "I'm not quite sure about that yet. Could you rephrase, or type 'help' to see supported topics?",
    "Hmm, I don't have a confident answer for that. Try asking about business hours, project submission, or certificates.",
    "Sorry, I didn't catch that. Type 'help' for a list of topics I can assist with.",
]


def load_faq_dataset(file_path=None):
    """Load greetings and FAQ entries from a JSON dataset file.

    Returns a dictionary with keys 'greetings' (list[str]) and 'faqs' (list[dict]).
    Falls back cleanly to built-in empty lists on missing or invalid JSON.
    """
    path = Path(file_path) if file_path else DEFAULT_FAQ_FILE
    default_data = {"greetings": [], "faqs": []}

    if not path.exists():
        return default_data

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return default_data

    greetings = data.get("greetings", [])
    faqs = data.get("faqs", [])
    if not isinstance(greetings, list):
        greetings = []
    if not isinstance(faqs, list):
        faqs = []

    return {"greetings": greetings, "faqs": faqs}


def normalize_text(text):
    """Lowercase, strip punctuation/extra whitespace, and return cleaned string."""
    if not isinstance(text, str):
        return ""
    lowered = text.lower().strip()
    cleaned = re.sub(r"[^a-z0-9\s]", " ", lowered)
    return re.sub(r"\s+", " ", cleaned).strip()


def extract_keywords(text):
    """Extract meaningful tokens from text after normalization."""
    normalized = normalize_text(text)
    return [tok for tok in normalized.split() if tok and tok not in STOPWORDS]
