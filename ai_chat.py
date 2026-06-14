"""AI chat mode for JARVIS."""

import logging
from typing import List

from memory import get_memory_summary, save_conversation_entry

logger = logging.getLogger(__name__)


from knowledge import answer_knowledge_query


def generate_response(user_message: str, conversation_history: List[dict]) -> str:
    """Generate a simple AI-style response using conversation context."""
    summary = " ".join(entry["assistant"] for entry in conversation_history[-5:])
    user_message = user_message.strip()
    logger.info("Generating AI response for message: %s", user_message)

    knowledge_response = answer_knowledge_query(user_message)
    if knowledge_response:
        return knowledge_response

    lower_message = user_message.lower()
    if "hello" in lower_message or "hi" in lower_message:
        return "Hello sir. How can I assist you today?"
    if "how are you" in lower_message:
        return "I am operating within normal parameters."
    if "name" in lower_message:
        return "I am JARVIS, your personal assistant."
    if "memory" in lower_message:
        return "I can remember our conversation and reference it when needed."

    if "time" in lower_message and "date" in lower_message:
        return "I can tell you the current time and date through the system tools panel."

    if "weather" in lower_message:
        return "You can ask me the current weather by saying, what is the weather."

    if "repeat" in lower_message or "again" in lower_message:
        return "I am still here, sir. Please continue."

    if summary:
        return f"I have previously said: {summary}. What would you like to do next?"
    return "I am ready for your next command, sir."


def chat(user_message: str) -> str:
    """Process chat mode conversation and save the exchange."""
    history = get_memory_summary(limit=20)
    response = generate_response(user_message, history)
    save_conversation_entry(user_message, response)
    logger.info("AI chat response generated")
    return response
