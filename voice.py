"""Voice synthesis and recognition for JARVIS."""

import importlib
import logging
import platform
import threading
import time
from typing import Dict, List, Optional, Tuple

from config import IS_ANDROID

logger = logging.getLogger(__name__)

pyttsx3 = None
sr = None
sd = None
np = None

MISSING_DEPENDENCIES: List[str] = []


def _safe_import(name: str):
    try:
        return importlib.import_module(name)
    except ImportError:
        MISSING_DEPENDENCIES.append(name)
        logger.warning("Missing voice dependency: %s", name)
        return None


if not IS_ANDROID:
    pyttsx3 = _safe_import("pyttsx3")
    sr = _safe_import("speech_recognition")
    sd = _safe_import("sounddevice")
    np = _safe_import("numpy")

DEFAULT_SAMPLE_RATE = 16000
DEFAULT_CHANNELS = 1
DEFAULT_PHRASE_TIME_LIMIT = 8
DEFAULT_LISTEN_TIMEOUT = 5
DEFAULT_VAD_MULTIPLIER = 3.5
DEFAULT_SPEAKER_TONE_FREQUENCY = 440
DEFAULT_SPEAKER_TONE_DURATION = 0.5


class VoiceError(Exception):
    pass


class VoiceRecognitionError(VoiceError):
    pass


class AudioDeviceError(VoiceError):
    pass


class TextToSpeechError(VoiceError):
    pass


def get_missing_dependencies() -> List[str]:
    return sorted(set(MISSING_DEPENDENCIES))


def get_device_list() -> Tuple[List[str], List[str]]:
    """Return lists of available input and output device names."""
    input_names: List[str] = []
    output_names: List[str] = []

    for index, device in enumerate(_query_audio_devices()):
        name = device.get("name", f"Device {index}")
        if device.get("max_input_channels", 0) > 0:
            input_names.append(name)
        if device.get("max_output_channels", 0) > 0:
            output_names.append(name)

    return input_names, output_names


def _query_audio_devices() -> List[Dict]:
    if sd is None:
        return []
    try:
        return sd.query_devices()
    except Exception as error:
        logger.exception("Unable to query audio devices: %s", error)
        return []


def _default_device_index(default_device: Optional[Tuple[int, int]]) -> Tuple[Optional[int], Optional[int]]:
    if default_device is None:
        return None, None
    if isinstance(default_device, (tuple, list)) and len(default_device) >= 2:
        return default_device[0], default_device[1]
    if isinstance(default_device, int):
        return default_device, default_device
    return None, None


def _get_device_info(device_index: Optional[int]) -> Optional[Dict]:
    if sd is None or device_index is None:
        return None
    try:
        return sd.query_devices(device_index)
    except Exception as error:
        logger.warning("Unable to query audio device info for index %s: %s", device_index, error)
        return None


def get_default_input_device_name() -> str:
    if sd is None:
        return ""
    try:
        input_index, _ = _default_device_index(sd.default.device)
        if input_index is None:
            return ""
        device = sd.query_devices(input_index)
        return device.get("name", "")
    except Exception:
        return ""


def get_default_output_device_name() -> str:
    if sd is None:
        return ""
    try:
        _, output_index = _default_device_index(sd.default.device)
        if output_index is None:
            return ""
        device = sd.query_devices(output_index)
        return device.get("name", "")
    except Exception:
        return ""


def create_speech_engine() -> "pyttsx3.Engine":
    if IS_ANDROID:
        try:
            from plyer import tts
        except ImportError as error:
            raise TextToSpeechError("Android TTS is not available.") from error

        class PlyerTtsWrapper:
            def __init__(self, tts_module):
                self._tts = tts_module

            def say(self, text: str) -> None:
                self._tts.speak(text)

            def runAndWait(self) -> None:
                return

        return PlyerTtsWrapper(tts)

    if pyttsx3 is None:
        raise TextToSpeechError("pyttsx3 is not installed")

    try:
        driver_name = "sapi5" if platform.system() == "Windows" else None
        engine = pyttsx3.init(driverName=driver_name)
        voices = engine.getProperty("voices")
        for voice in voices:
            voice_name = getattr(voice, "name", "") or ""
            voice_id = getattr(voice, "id", "") or ""
            if "male" in voice_name.lower() or "male" in voice_id.lower():
                engine.setProperty("voice", voice_id)
                break
        engine.setProperty("rate", 170)
        engine.setProperty("volume", 1.0)
        logger.info("Speech engine initialized with voice: %s", engine.getProperty("voice"))
        return engine
    except Exception as error:
        logger.exception("Unable to initialize speech engine: %s", error)
        raise TextToSpeechError("Text-to-speech engine could not be initialized") from error


class VoiceAssistant:
    """Handle text-to-speech and voice recognition."""

    def __init__(self) -> None:
        self.engine = None
        self.recognizer = None
        self.voice_mode_enabled = True
        self.wake_word_enabled = True
        self.selected_microphone_name: Optional[str] = None
        self.selected_speaker_name: Optional[str] = None
        self.selected_input_device_index: Optional[int] = None
        self.selected_output_device_index: Optional[int] = None

        if sr is not None:
            self.recognizer = sr.Recognizer()

        self._refresh_audio_devices()
        self._apply_default_audio_devices()

    def _refresh_audio_devices(self) -> None:
        self.input_devices = []
        self.output_devices = []

        for index, device in enumerate(_query_audio_devices()):
            if device.get("max_input_channels", 0) > 0:
                self.input_devices.append((index, device.get("name", "Unknown input")))
            if device.get("max_output_channels", 0) > 0:
                self.output_devices.append((index, device.get("name", "Unknown output")))

    def _apply_default_audio_devices(self) -> None:
        default_mic = get_default_input_device_name()
        default_speaker = get_default_output_device_name()

        self.selected_microphone_name = self.selected_microphone_name or default_mic or (
            self.input_devices[0][1] if self.input_devices else None
        )
        self.selected_speaker_name = self.selected_speaker_name or default_speaker or (
            self.output_devices[0][1] if self.output_devices else None
        )

        if self.selected_microphone_name:
            try:
                self.set_input_device_by_name(self.selected_microphone_name)
            except AudioDeviceError:
                self.selected_input_device_index = self.input_devices[0][0] if self.input_devices else None

        if self.selected_speaker_name:
            try:
                self.set_output_device_by_name(self.selected_speaker_name)
            except AudioDeviceError:
                self.selected_output_device_index = self.output_devices[0][0] if self.output_devices else None

    def get_input_device_names(self) -> List[str]:
        return [f"{index}: {name}" for index, name in self.input_devices]

    def get_output_device_names(self) -> List[str]:
        return [f"{index}: {name}" for index, name in self.output_devices]

    def _resolve_device_label(self, label: str | int, devices: List[Tuple[int, str]]) -> Optional[int]:
        if isinstance(label, int):
            if any(label == device_index for device_index, _ in devices):
                return label
            return None

        if isinstance(label, str):
            if label.isdigit():
                index = int(label)
                if any(index == device_index for device_index, _ in devices):
                    return index
            if ": " in label:
                prefix, _ = label.split(": ", 1)
                if prefix.isdigit():
                    index = int(prefix)
                    if any(index == device_index for device_index, _ in devices):
                        return index
            matches = [index for index, device_name in devices if device_name == label]
            return matches[0] if matches else None

        return None

    def set_input_device_by_name(self, name: str) -> None:
        device_index = self._resolve_device_label(name, self.input_devices)
        if device_index is None:
            raise AudioDeviceError(f"Selected microphone '{name}' is not available")
        self.selected_input_device_index = device_index
        self.selected_microphone_name = name
        if sd is not None:
            _, default_output = _default_device_index(sd.default.device)
            if default_output is not None:
                sd.default.device = (self.selected_input_device_index, default_output)
            else:
                sd.default.device = self.selected_input_device_index

    def set_output_device_by_name(self, name: str) -> None:
        device_index = self._resolve_device_label(name, self.output_devices)
        if device_index is None:
            raise AudioDeviceError(f"Selected speaker '{name}' is not available")
        self.selected_output_device_index = device_index
        self.selected_speaker_name = name
        if sd is not None:
            default_input, _ = _default_device_index(sd.default.device)
            if default_input is not None:
                sd.default.device = (default_input, self.selected_output_device_index)
            else:
                sd.default.device = self.selected_output_device_index

    def test_microphone(self) -> str:
        if sd is None or np is None:
            raise AudioDeviceError("Sound input support requires the sounddevice and numpy packages.")

        if self.selected_input_device_index is not None:
            device_name = self.selected_microphone_name
            device = self.selected_input_device_index
        else:
            device_name = get_default_input_device_name() or "default microphone"
            device = None

        device_info = _get_device_info(device)
        samplerate = int(device_info["default_samplerate"]) if device_info and device_info.get("default_samplerate") else DEFAULT_SAMPLE_RATE
        channels = int(min(device_info.get("max_input_channels", DEFAULT_CHANNELS), DEFAULT_CHANNELS)) if device_info else DEFAULT_CHANNELS

        logger.info("Testing microphone on device: %s (%s) at %sHz %s channels", device_name, device, samplerate, channels)
        duration_seconds = 1.0
        try:
            recording = sd.rec(
                int(samplerate * duration_seconds),
                samplerate=samplerate,
                channels=channels,
                dtype="int16",
                device=device,
            )
            sd.wait()
        except Exception as error:
            logger.exception("Microphone test failed: %s", error)
            raise AudioDeviceError(f"Could not record from the selected microphone: {error}") from error

        levels = np.abs(np.asarray(recording, dtype=np.int16).flatten())
        if not levels.size or levels.mean() < 120:
            raise AudioDeviceError(
                "Microphone appears silent. Please check your microphone and speak louder during the test."
            )

        return f"Microphone test succeeded on {device_name}."

    def test_speaker(self) -> str:
        if sd is None or np is None:
            raise AudioDeviceError("Speaker testing requires the sounddevice and numpy packages.")

        if self.selected_output_device_index is not None:
            device_name = self.selected_speaker_name
            device = self.selected_output_device_index
        else:
            device_name = get_default_output_device_name() or "default speaker"
            device = None

        logger.info("Testing speaker on device: %s", device_name)
        sample_rate = 44100
        t = np.linspace(0, DEFAULT_SPEAKER_TONE_DURATION, int(sample_rate * DEFAULT_SPEAKER_TONE_DURATION), False)
        tone = 0.2 * np.sin(DEFAULT_SPEAKER_TONE_FREQUENCY * 2 * np.pi * t)

        try:
            sd.play(tone.astype(np.float32), samplerate=sample_rate, device=device)
            sd.wait()
        except Exception as error:
            logger.exception("Speaker test failed: %s", error)
            raise AudioDeviceError(f"Could not play audio on the selected speaker: {error}") from error

        return f"Speaker test succeeded on {device_name}."

    def speak(self, text: str) -> None:
        logger.info("Speaking: %s", text)

        if not hasattr(self, '_tts_lock'):
            self._tts_lock = threading.Lock()

        with self._tts_lock:
            if IS_ANDROID:
                try:
                    from plyer import tts
                    tts.speak(text)
                    return
                except Exception as error:
                    logger.warning("Android TTS failed: %s", error)

            if platform.system() == "Windows":
                try:
                    self._sapi_speak(text)
                    return
                except Exception as error:
                    logger.warning("Windows native TTS failed, falling back to pyttsx3: %s", error)

            try:
                engine = create_speech_engine()
                engine.say(text)
                engine.runAndWait()
            except Exception as error:
                logger.exception("Speech output failed on fresh engine: %s", error)
                raise TextToSpeechError("Failed to speak the text.") from error

    def _sapi_speak(self, text: str) -> None:
        """Speak using native Windows SAPI for more stable repeated playback."""
        try:
            import comtypes.client
        except ImportError as error:
            raise TextToSpeechError("Native Windows speech synthesis is unavailable.") from error

        voice = comtypes.client.CreateObject("SAPI.SpVoice")

        try:
            voice.Rate = 0
        except Exception:
            pass

        try:
            voice.Volume = 100
        except Exception:
            pass

        try:
            voices = voice.GetVoices()
            for i in range(voices.Count):
                candidate = voices.Item(i)
                description = getattr(candidate, "GetDescription", None)
                name = description() if callable(description) else str(candidate)
                if "male" in name.lower():
                    voice.Voice = candidate
                    break
        except Exception:
            pass

        voice.Speak(text, 0)

    def _recognize_audio(self, audio: "sr.AudioData") -> str:
        try:
            result = self.recognizer.recognize_google(audio)
            logger.info("Recognized speech: %s", result)
            return result.lower()
        except sr.UnknownValueError:
            logger.warning("Speech recognition could not understand audio")
            raise VoiceRecognitionError("I could not understand what you said. Please try again.")
        except sr.RequestError as error:
            logger.exception("Speech recognition service failed: %s", error)
            raise VoiceRecognitionError(
                "Speech recognition service is unavailable. Check your internet connection."
            ) from error

    def _record_with_sounddevice(self, timeout: int, phrase_time_limit: int) -> tuple[bytes, int]:
        if sd is None or np is None:
            raise AudioDeviceError("Sounddevice recording support is unavailable.")

        device = self.selected_input_device_index
        device_info = _get_device_info(device)
        samplerate = int(device_info["default_samplerate"]) if device_info and device_info.get("default_samplerate") else DEFAULT_SAMPLE_RATE
        channels = int(min(device_info.get("max_input_channels", DEFAULT_CHANNELS), DEFAULT_CHANNELS)) if device_info else DEFAULT_CHANNELS
        total_frames = int(samplerate * phrase_time_limit)
        logger.info("Recording audio for up to %s seconds from device index %s at %sHz %s channels", phrase_time_limit, device, samplerate, channels)

        try:
            recording = sd.rec(
                total_frames,
                samplerate=samplerate,
                channels=channels,
                dtype="int16",
                device=device,
            )
            sd.wait()
        except Exception as error:
            logger.exception("Sounddevice capture failed: %s", error)
            raise AudioDeviceError(f"Unable to capture audio from the microphone: {error}") from error

        audio_data = np.asarray(recording, dtype=np.int16).flatten()
        if audio_data.size == 0:
            raise VoiceRecognitionError("No audio data was captured from the microphone.")

        # Compute ambient level using the device samplerate so VAD thresholds are consistent
        ambient_len = min(len(audio_data), int(samplerate * 0.4))
        ambient_level = float(np.abs(audio_data[:ambient_len]).mean() or 1)
        threshold = max(ambient_level * DEFAULT_VAD_MULTIPLIER, 150)

        speech_mask = np.abs(audio_data) > threshold
        if not speech_mask.any():
            raise VoiceRecognitionError("I did not detect any speech. Please speak more clearly.")

        start = max(0, int(np.argmax(speech_mask) - samplerate * 0.1))
        end = len(audio_data) - max(0, int(np.argmax(speech_mask[::-1]) - samplerate * 0.1))
        chunk = audio_data[start:end]
        if chunk.size == 0:
            raise VoiceRecognitionError("Speech detection identified only silence.")

        return chunk.tobytes(), samplerate

    def _listen_with_sounddevice(self, timeout: int, phrase_time_limit: int) -> str:
        raw_audio, samplerate = self._record_with_sounddevice(timeout=timeout, phrase_time_limit=phrase_time_limit)
        if sr is None:
            raise VoiceRecognitionError("SpeechRecognition is not installed.")

        # Provide the actual device samplerate to SpeechRecognition for accurate decoding
        audio_data = sr.AudioData(raw_audio, samplerate, 2)
        return self._recognize_audio(audio_data)

    def _listen_with_speech_recognition(self, timeout: int, phrase_time_limit: int) -> str:
        if sr is None:
            raise VoiceRecognitionError("SpeechRecognition is not installed.")

        try:
            with sr.Microphone(device_index=self.selected_input_device_index) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.7)
                logger.info("Listening for voice command via Microphone()...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except Exception as error:
            logger.exception("Microphone capture failed: %s", error)
            raise AudioDeviceError("Unable to capture audio from the microphone.") from error

        return self._recognize_audio(audio)

    def listen(self, timeout: int = DEFAULT_LISTEN_TIMEOUT, phrase_time_limit: int = DEFAULT_PHRASE_TIME_LIMIT) -> str:
        if self.recognizer is None:
            raise VoiceRecognitionError("Speech recognition is unavailable.")

        if sd is not None and np is not None and self.input_devices:
            return self._listen_with_sounddevice(timeout=timeout, phrase_time_limit=phrase_time_limit)

        return self._listen_with_speech_recognition(timeout=timeout, phrase_time_limit=phrase_time_limit)

    def has_wake_word(self, phrase: str, wake_word: str) -> bool:
        return wake_word.lower() in phrase.lower()

    def apply_settings(self, settings: Dict) -> None:
        self.voice_mode_enabled = bool(settings.get("voice_mode", True))
        self.wake_word_enabled = bool(settings.get("wake_word_enabled", True))
        microphone_name = settings.get("selected_microphone")
        speaker_name = settings.get("selected_speaker")

        if microphone_name:
            try:
                self.set_input_device_by_name(microphone_name)
            except AudioDeviceError:
                logger.warning("Selected microphone not available: %s", microphone_name)

        if speaker_name:
            try:
                self.set_output_device_by_name(speaker_name)
            except AudioDeviceError:
                logger.warning("Selected speaker not available: %s", speaker_name)
