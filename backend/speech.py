import speech_recognition as sr
import pyttsx3
import logging
from typing import Optional
from config.settings import SPEECH_TIMEOUT, SPEECH_PHRASE_TIMEOUT, TTS_RATE, TTS_VOLUME

logger = logging.getLogger(__name__)

class SpeechHandler:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = pyttsx3.init()
        self._setup_tts()
        self._calibrate_microphone()
    
    def _setup_tts(self):
        """Configure text-to-speech engine"""
        self.tts_engine.setProperty('rate', TTS_RATE)
        self.tts_engine.setProperty('volume', TTS_VOLUME)
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            logger.info("Microphone calibrated successfully")
        except Exception as e:
            logger.error(f"Failed to calibrate microphone: {e}")
    
    def listen_for_speech(self) -> Optional[str]:
        """Listen for speech and return transcribed text"""
        try:
            with self.microphone as source:
                logger.info("Listening for speech...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=SPEECH_TIMEOUT,
                    phrase_time_limit=SPEECH_PHRASE_TIMEOUT
                )
            
            logger.info("Processing speech...")
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Speech recognized: {text}")
            return text.lower().strip()
            
        except sr.WaitTimeoutError:
            logger.warning("Speech timeout - no speech detected")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand speech")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in speech recognition: {e}")
            return None
    
    def speak(self, text: str):
        """Convert text to speech"""
        try:
            logger.info(f"Speaking: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS error: {e}")
    
    def stop_speaking(self):
        """Stop current speech"""
        try:
            self.tts_engine.stop()
        except Exception as e:
            logger.error(f"Error stopping TTS: {e}")