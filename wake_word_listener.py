import logging
import threading
import time
from typing import Callable

from config import DEFAULT_WAKE_WORD
from voice import VoiceAssistant

logger = logging.getLogger(__name__)


class WakeWordListener:
    def __init__(self, voice_assistant: VoiceAssistant, wake_callback: Callable[[str], None], sensitivity: float = 1.0):
        self.voice_assistant = voice_assistant
        self.wake_callback = wake_callback
        self.sensitivity = max(0.2, min(2.0, sensitivity))
        self.running = False
        self.thread = None
        self.state = "sleeping"
        self._pause_event = threading.Event()

    def start(self) -> None:
        if self.running:
            return
        self.running = True
        self._pause_event.clear()
        self.thread = threading.Thread(target=self._background_listen, daemon=True)
        self.thread.start()
        logger.info("Wake-word listener started")

    def stop(self) -> None:
        self.running = False
        self._pause_event.set()

    def pause(self) -> None:
        self._pause_event.set()
        logger.info("Wake-word listener paused")

    def resume(self) -> None:
        self._pause_event.clear()
        logger.info("Wake-word listener resumed")

    def _background_listen(self) -> None:
        while self.running:
            if self._pause_event.is_set():
                time.sleep(0.1)
                continue

            try:
                if not self.voice_assistant.wake_word_enabled:
                    time.sleep(0.5)
                    continue

                phrase = self.voice_assistant.listen(timeout=4, phrase_time_limit=2)
                if not phrase:
                    continue

                logger.info("Wake-word candidate phrase: %s", phrase)
                if self.voice_assistant.has_wake_word(phrase, DEFAULT_WAKE_WORD):
                    self.state = "awake"
                    logger.info("Wake word detected: %s", phrase)
                    self.wake_callback(phrase)
                    time.sleep(0.5)
                else:
                    self.state = "sleeping"
            except Exception as error:
                logger.warning("Wake-word listen error: %s", error)
                time.sleep(1.0)

    def set_sensitivity(self, sensitivity: float) -> None:
        self.sensitivity = max(0.2, min(2.0, sensitivity))
