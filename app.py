"""
Thoughtful AI Customer Support Agent — Chat UI
Run with: python app.py
"""

import gradio as gr
from agent import load_dataset, get_answer

# Load dataset once at startup; reuse for all messages
try:
    QA_PAIRS = load_dataset()
except Exception as e:
    QA_PAIRS = []
    print(f"Warning: Could not load dataset: {e}. Only fallback responses will be used.")


def chat(message: str, history: list[tuple[str, str]]) -> tuple[list[tuple[str, str]], str]:
    """
    Handle one user message: compute agent response and return updated history.
    history is list of (user_msg, assistant_msg).
    """
    if not message or not message.strip():
        return history, ""

    try:
        response = get_answer(message.strip(), QA_PAIRS)
    except Exception as e:
        response = f"Something went wrong: {e}. Please try again or rephrase your question."

    history = history + [(message.strip(), response)]
    return history, ""


def main():
    demo = gr.ChatInterface(
        fn=chat,
        title="Thoughtful AI Support",
        description=(
            "Ask about Thoughtful AI's agents (e.g. EVA, CAM, PHIL). "
            "I'll answer from our knowledge base or suggest related topics."
        ),
        type="messages",
        examples=[
            "What does EVA do?",
            "Tell me about Thoughtful AI's Agents.",
            "How does PHIL work?",
        ],
        retry_btn=None,
        undo_btn=None,
    )
    demo.launch()


if __name__ == "__main__":
    main()
