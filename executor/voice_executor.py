import logging
from typing import Dict, Any, Tuple
from .base_executor import BaseExecutor
from config.settings import WAKE_WORD, CONTINUOUS_LISTENING

logger = logging.getLogger(__name__)

class VoiceExecutor(BaseExecutor):
    """Executor for voice control operations"""
    
    def __init__(self):
        super().__init__()
        self.wake_word_enabled = False
        self.continuous_listening = CONTINUOUS_LISTENING
        self.current_language = "en-US"
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute voice control intent"""
        try:
            action = intent_data.get("action")
            
            if self.dry_run_check(intent_data):
                return True, f"Dry run: Would execute voice action '{action}'"
            
            if action == "enable_wake_word":
                return self._enable_wake_word(intent_data)
            elif action == "disable_wake_word":
                return self._disable_wake_word()
            elif action == "set_language":
                return self._set_language(intent_data)
            elif action == "continuous_listening":
                return self._toggle_continuous_listening(intent_data)
            elif action == "voice_confirmation":
                return self._enable_voice_confirmation(intent_data)
            else:
                return False, f"Unknown voice action: {action}"
                
        except Exception as e:
            logger.error(f"Voice executor error: {e}")
            return False, f"Voice control failed: {str(e)}"
        finally:
            self.log_action(intent_data, True, "Voice control executed")
    
    def _enable_wake_word(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Enable wake word detection"""
        wake_word = intent_data.get("wake_word", WAKE_WORD)
        self.wake_word_enabled = True
        return True, f"Wake word '{wake_word}' enabled"
    
    def _disable_wake_word(self) -> Tuple[bool, str]:
        """Disable wake word detection"""
        self.wake_word_enabled = False
        return True, "Wake word disabled"
    
    def _set_language(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Set speech recognition language"""
        language = intent_data.get("language", "en-US")
        self.current_language = language
        return True, f"Language set to {language}"
    
    def _toggle_continuous_listening(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Toggle continuous listening mode"""
        enabled = intent_data.get("enabled", True)
        self.continuous_listening = enabled
        status = "enabled" if enabled else "disabled"
        return True, f"Continuous listening {status}"
    
    def _enable_voice_confirmation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Enable voice confirmations for actions"""
        return True, "Voice confirmations enabled"