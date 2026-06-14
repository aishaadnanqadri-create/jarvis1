"""Assistant coordination layer for JARVIS."""

import logging

from commands import execute_command
from config import DEFAULT_SLEEP_WORD, DEFAULT_WAKE_WORD, SLEEP_KEYWORDS
from memory import get_memory_summary, save_conversation_entry
from voice import VoiceAssistant, create_speech_engine

logger = logging.getLogger(__name__)


class JarvisAssistant:
    """Central command controller for JARVIS."""

    def __init__(self, voice=None) -> None:
        self.voice = voice if voice is not None else VoiceAssistant()
        self.last_history = get_memory_summary()
        self.sleeping = False

    def is_sleep_command(self, phrase: str) -> bool:
        """Detect whether the supplied phrase should put JARVIS to sleep."""
        lower_phrase = phrase.lower()
        return any(keyword in lower_phrase for keyword in SLEEP_KEYWORDS)

    def wake_up(self) -> str:
        """Wake JARVIS from sleep mode."""
        self.sleeping = False
        logger.info("JARVIS awakened from sleep mode")
        return "I am awake, sir. How can I assist you?"

    def sleep_mode(self) -> str:
        """Put JARVIS into sleep mode."""
        self.sleeping = True
        logger.info("JARVIS entering sleep mode")
        return "Entering sleep mode. Say Jarvis when you need me again."

    def process_text_command(self, command: str) -> str:
        """Process a text command and optionally speak the response."""
        logger.info("Processing text command: %s", command)
        command_lower = command.strip().lower()

        if self.sleeping and DEFAULT_WAKE_WORD not in command_lower:
            return "JARVIS is sleeping. Say Jarvis to wake me."

        if self.is_sleep_command(command_lower):
            return self.sleep_mode()

        if self.sleeping and DEFAULT_WAKE_WORD in command_lower:
            command_lower = command_lower.replace(DEFAULT_WAKE_WORD, "", 1).strip()
            wake_response = self.wake_up()
            if not command_lower:
                save_conversation_entry(command, wake_response)
                self.last_history = get_memory_summary()
                return wake_response
            command = command_lower

        response = execute_command(command)
        save_conversation_entry(command, response)
        self.last_history = get_memory_summary()
        return response

    def process_voice_command(self, bypass_wake_word: bool = False) -> str:
        """Listen for a voice command, handle the wake word and sleep mode, and execute it."""
        try:
            phrase = self.voice.listen()
        except Exception as error:
            logger.exception("Voice listening failed")
            return str(error)

        if not phrase:
            return "I did not catch that. Please repeat the command."

        if self.is_sleep_command(phrase):
            response = self.sleep_mode()
            save_conversation_entry(phrase, response)
            self.last_history = get_memory_summary()
            return response

        if self.sleeping:
            if self.voice.wake_word_enabled:
                if self.voice.has_wake_word(phrase, DEFAULT_WAKE_WORD):
                    response = self.wake_up()
                    save_conversation_entry(phrase, response)
                    self.last_history = get_memory_summary()
                    return response
                return "JARVIS is sleeping. Say Jarvis to wake me."
            response = self.wake_up()
            save_conversation_entry(phrase, response)
            self.last_history = get_memory_summary()
            return response

        if not bypass_wake_word and self.voice.wake_word_enabled and not self.voice.has_wake_word(phrase, DEFAULT_WAKE_WORD):
            return "Please say the wake word Jarvis before issuing a voice command."

        response = execute_command(phrase)
        save_conversation_entry(phrase, response)
        self.last_history = get_memory_summary()
        return response

    def speak_response(self, response: str) -> None:
        """Speak a response using text-to-speech."""
        if not response:
            return

        # Try to speak; if the engine is missing or fails, attempt one recreate+retry.
        try:
            self.voice.speak(response)
            return
        except Exception:
            logger.exception("Initial speech output failed, attempting to reinitialize TTS engine")

        # Attempt to recreate engine and retry once
        try:
            if getattr(self.voice, "engine", None) is None:
                self.voice.engine = create_speech_engine()
            else:
                # force recreate to recover from potential engine dead state
                self.voice.engine = create_speech_engine()
            self.voice.speak(response)
        except Exception as error:
            logger.exception("Retrying TTS failed: %s", error)
            # Raise so GUI can show a visible error to the user
            raise
