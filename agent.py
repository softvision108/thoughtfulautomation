"""
Thoughtful AI Customer Support Agent
Retrieves answers from a predefined QA dataset with fallback for unrelated questions.
"""
from __future__ import annotations

import json
from pathlib import Path
from difflib import SequenceMatcher

# Default path to the dataset (next to this file)
DATASET_PATH = Path(__file__).parent / "temp.json"

# Minimum similarity (0-1) to consider a match (avoids matching off-topic questions)
SIMILARITY_THRESHOLD = 0.5

# Agent name keywords: boost similarity when user and question share the same keyword
AGENT_KEYWORDS = ("eva", "cam", "phil")

# Fallback when no matching question is found
FALLBACK_RESPONSE = (
    "I'm not sure about that. I can help with questions about Thoughtful AI's agents, "
    "such as EVA (eligibility verification), CAM (claims processing), and PHIL (payment posting). "
    "Could you rephrase or ask something about our agents?"
)


def _normalize(text: str) -> str:
    """Normalize text for comparison: lowercase, strip, collapse whitespace."""
    if not text or not isinstance(text, str):
        return ""
    return " ".join(text.lower().strip().split())


def _similarity(a: str, b: str) -> float:
    """Return similarity ratio between two strings (0 to 1)."""
    na, nb = _normalize(a), _normalize(b)
    if not na or not nb:
        return 0.0
    return SequenceMatcher(None, na, nb).ratio()


def load_dataset(path: Path | None = None) -> list[dict]:
    """Load QA pairs from JSON. Returns list of {question, answer}. Raises on invalid data."""
    file_path = path or DATASET_PATH
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    with open(file_path, encoding="utf-8") as f:
        data = json.load(f)

    questions = data.get("questions")
    if not isinstance(questions, list):
        raise ValueError("Dataset must contain a 'questions' array")

    out = []
    for i, item in enumerate(questions):
        if not isinstance(item, dict):
            raise ValueError(f"questions[{i}] must be an object")
        q = item.get("question")
        a = item.get("answer")
        if not q or not a:
            raise ValueError(f"questions[{i}] must have 'question' and 'answer'")
        out.append({"question": str(q).strip(), "answer": str(a).strip()})
    return out


def _score_pair(user_norm: str, question: str) -> float:
    """Similarity score with boost when user and question share an agent keyword."""
    ratio = _similarity(user_norm, question)
    q_norm = _normalize(question)
    for kw in AGENT_KEYWORDS:
        if kw in user_norm and kw in q_norm:
            ratio += 0.15  # boost so the right agent wins when user names EVA/CAM/PHIL
            break
    return ratio


def get_answer(user_message: str, qa_pairs: list[dict] | None = None) -> str:
    """
    Return the best matching answer for the user message, or fallback if no good match.
    """
    if not user_message or not _normalize(user_message):
        return "Please ask a question about Thoughtful AI's agents (e.g. EVA, CAM, PHIL)."

    if qa_pairs is None:
        try:
            qa_pairs = load_dataset()
        except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
            return f"Sorry, I couldn't load the knowledge base: {e}. Please try again later."

    user_norm = _normalize(user_message)
    best_ratio = 0.0
    best_answer = None
    for pair in qa_pairs:
        ratio = _score_pair(user_norm, pair["question"])
        if ratio > best_ratio:
            best_ratio = ratio
            best_answer = pair["answer"]

    if best_ratio >= SIMILARITY_THRESHOLD and best_answer:
        return best_answer
    return FALLBACK_RESPONSE
