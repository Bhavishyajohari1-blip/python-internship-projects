#!/usr/bin/env python3
"""Rule-Based Interactive Terminal Assistant / Chatbot.

Features:
- Loads greetings and FAQ entries from data/sample_faq.json
- Normalizes input with regex keyword extraction
- Multi-intent matching with confidence scoring
- Conversational state management: GREETING -> INTENT_IDENTIFICATION -> RESOLUTION -> EXIT
- Graceful fallback handling, error handling, and clean exit commands ('bye', 'exit', 'quit')
"""

import re
import sys
from intents import (
    FALLBACK_RESPONSES,
    INTENT_RULES,
    extract_keywords,
    load_faq_dataset,
    normalize_text,
)

EXIT_COMMANDS = {"bye", "exit", "quit", "goodbye"}

# Conversational states
STATE_GREETING = "GREETING"
STATE_INTENT_ID = "INTENT_IDENTIFICATION"
STATE_RESOLUTION = "RESOLUTION"
STATE_EXIT = "EXIT"


class RuleBasedChatbot:
    """Interactive rule-based chatbot with state management and multi-intent support."""

    def __init__(self, faq_path=None, confidence_threshold=0.35):
        self.dataset = load_faq_dataset(faq_path)
        self.confidence_threshold = confidence_threshold
        self.state = STATE_GREETING
        self.history = []
        self._fallback_idx = 0
        self._greeting_phrases = {
            normalize_text(g) for g in self.dataset.get("greetings", []) if normalize_text(g)
        }
        self._faq_entries = self.dataset.get("faqs", [])

        # Override built-in answers with matching FAQ entries from JSON if present
        self._sync_faq_answers()

    def _sync_faq_answers(self):
        """Ensure FAQ answers in JSON are used as the source of truth for matching intents."""
        for entry in self._faq_entries:
            q_norm = normalize_text(entry.get("question", ""))
            ans = entry.get("answer", "").strip()
            if not q_norm or not ans:
                continue
            if "hour" in q_norm or "operation" in q_norm:
                INTENT_RULES["hours"]["response"] = ans
            elif "submit" in q_norm or "project" in q_norm:
                INTENT_RULES["submission"]["response"] = ans
            elif "certificate" in q_norm:
                INTENT_RULES["certificate"]["response"] = ans

    def _match_intents(self, raw_text):
        """Return a list of (intent_name, confidence, response) sorted by confidence desc."""
        cleaned = normalize_text(raw_text)
        tokens = set(extract_keywords(raw_text))
        matches = []

        # Exact exit check first
        if cleaned in EXIT_COMMANDS:
            return [("exit", 1.0, INTENT_RULES["exit"]["response"])]

        # Check greetings from JSON dataset
        if cleaned in self._greeting_phrases:
            matches.append(("greeting", 0.95, INTENT_RULES["greeting"]["response"]))

        # Score rule-based intents via regex patterns + keyword overlap
        for intent_name, rule in INTENT_RULES.items():
            if intent_name == "exit":
                continue

            regex_hits = sum(
                1 for pat in rule["patterns"] if re.search(pat, raw_text, flags=re.IGNORECASE)
            )
            kw_set = set(rule["keywords"])
            kw_hits = len(tokens.intersection(kw_set))

            score = 0.0
            if regex_hits > 0:
                score += 0.65 + min(0.25, (regex_hits - 1) * 0.1)
            if kw_hits > 0 and kw_set:
                score += min(0.35, 0.2 * kw_hits)

            score = min(1.0, round(score, 2))
            if score >= self.confidence_threshold:
                # Avoid duplicate greeting entry if already matched via JSON
                if intent_name == "greeting" and any(m[0] == "greeting" for m in matches):
                    continue
                matches.append((intent_name, score, rule["response"]))

        # Also score custom FAQ entries directly via keyword overlap
        for idx, entry in enumerate(self._faq_entries):
            q_text = entry.get("question", "")
            ans = entry.get("answer", "")
            q_tokens = set(extract_keywords(q_text))
            if not q_tokens:
                continue
            overlap = len(tokens.intersection(q_tokens))
            ratio = overlap / len(q_tokens)
            if ratio >= 0.5 and not matches:
                matches.append((f"faq_{idx + 1}", round(min(1.0, ratio), 2), ans))

        matches.sort(key=lambda item: item[1], reverse=True)
        return matches

    def _next_fallback(self):
        """Cycle gracefully through fallback responses."""
        msg = FALLBACK_RESPONSES[self._fallback_idx % len(FALLBACK_RESPONSES)]
        self._fallback_idx += 1
        return msg

    def get_response(self, user_input):
        """Process one user message, update conversation state, and return a dict result.

        Result keys:
          - 'reply'       : str response text
          - 'intents'     : list of matched intent names
          - 'confidence'  : float top confidence score (0.0 if fallback)
          - 'state'       : updated conversational state
          - 'should_exit' : bool
        """
        if not isinstance(user_input, str) or not user_input.strip():
            self.state = STATE_INTENT_ID
            return {
                "reply": "Please type a question or message. Type 'help' to see what I can do.",
                "intents": [],
                "confidence": 0.0,
                "state": self.state,
                "should_exit": False,
            }

        raw = user_input.strip()
        cleaned = normalize_text(raw)

        # Special session command: history
        if cleaned == "history":
            self.state = STATE_RESOLUTION
            if not self.history:
                reply = "No messages recorded in this session yet."
            else:
                lines = [f"  {i}. [{item['intent']}] {item['user']}" for i, item in enumerate(self.history, 1)]
                reply = "Session History:\n" + "\n".join(lines)
            return {
                "reply": reply,
                "intents": ["history"],
                "confidence": 1.0,
                "state": self.state,
                "should_exit": False,
            }

        # State transition: move into intent identification
        self.state = STATE_INTENT_ID
        matches = self._match_intents(raw)

        if not matches:
            reply = self._next_fallback()
            result = {
                "reply": reply,
                "intents": ["fallback"],
                "confidence": 0.0,
                "state": STATE_INTENT_ID,
                "should_exit": False,
            }
            self.history.append({"user": raw, "intent": "fallback", "confidence": 0.0})
            return result

        # Handle exit intent cleanly
        if matches[0][0] == "exit":
            self.state = STATE_EXIT
            reply = matches[0][2]
            self.history.append({"user": raw, "intent": "exit", "confidence": matches[0][1]})
            return {
                "reply": reply,
                "intents": ["exit"],
                "confidence": matches[0][1],
                "state": self.state,
                "should_exit": True,
            }

        # Multi-intent response composition (ignore 'greeting' if paired with a substantive intent)
        substantive = [m for m in matches if m[0] != "greeting"]
        selected = substantive if substantive else matches

        # Filter to strong secondary intents for multi-intent queries
        top_score = selected[0][1]
        chosen = [m for m in selected if m[1] >= max(self.confidence_threshold, top_score - 0.35)]

        intent_names = [m[0] for m in chosen]
        if len(chosen) == 1:
            reply = chosen[0][2]
        else:
            parts = [f"- ({m[0].capitalize()}) {m[2]}" for m in chosen]
            reply = "I found answers to multiple questions:\n" + "\n".join(parts)

        self.state = STATE_RESOLUTION
        self.history.append(
            {"user": raw, "intent": ", ".join(intent_names), "confidence": top_score}
        )
        return {
            "reply": reply,
            "intents": intent_names,
            "confidence": top_score,
            "state": self.state,
            "should_exit": False,
        }


def run_cli(input_fn=input, output_fn=print, faq_path=None):
    """Run the interactive terminal chatbot loop."""
    bot = RuleBasedChatbot(faq_path=faq_path)
    output_fn("=" * 56)
    output_fn("  Rule-Based Terminal Assistant (Type 'help' or 'quit')")
    output_fn("=" * 56)
    output_fn(f"Bot [STATE={bot.state}]: Hello! How can I help you today?")
    output_fn("")

    while True:
        try:
            user_text = input_fn("You: ")
        except (EOFError, KeyboardInterrupt):
            output_fn("\nBot [STATE=EXIT]: Session ended. Goodbye!")
            break

        result = bot.get_response(user_text)
        intent_label = ", ".join(result["intents"]) if result["intents"] else "none"
        output_fn(
            f"Bot [{intent_label} | conf={result['confidence']:.2f} | state={result['state']}]: "
            f"{result['reply']}\n"
        )

        if result["should_exit"]:
            break


def main():
    """Entry point for running chatbot.py directly."""
    try:
        run_cli()
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
