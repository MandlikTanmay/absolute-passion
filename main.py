#!/usr/bin/env python3
"""
AI Assistant - Main Application Entry Point
A modular AI assistant with voice recognition and intent-based execution
"""

import sys
import logging
from pathlib import Path
from typing import Dict, Any, Tuple, List

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from backend.speech import SpeechHandler
from backend.llm import LLMHandler
from backend.permissions import PermissionManager
from executor import (
    AppExecutor, SystemExecutor, FileExecutor, BrowserExecutor,
    DeveloperExecutor, AutomationExecutor, MonitorExecutor,
    EmailExecutor, CalendarExecutor, TodoExecutor, VoiceExecutor,
    SecurityExecutor, CommunicationExecutor
)
from plugins.plugin_system import PluginManager
from schemas.intents import IntentType
from config.settings import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

class AIAssistant:
    """Main AI Assistant application"""
    
    def __init__(self):
        """Initialize the AI Assistant"""
        self.speech_handler = SpeechHandler()
        self.llm_handler = LLMHandler()
        self.permission_manager = PermissionManager()
        
        # Initialize plugin system
        self.plugin_manager = PluginManager()
        loaded_count, errors = self.plugin_manager.load_plugins()
        logger.info(f"Loaded {loaded_count} plugins")
        if errors:
            for error in errors:
                logger.warning(f"Plugin error: {error}")
        
        # Initialize executors
        self.executors = {
            IntentType.APP_LAUNCH: AppExecutor(),
            IntentType.APP_CLOSE: AppExecutor(),
            IntentType.WINDOW_CONTROL: AppExecutor(),  # Window control handled by AppExecutor
            IntentType.SYSTEM_CONTROL: SystemExecutor(),
            IntentType.SYSTEM_MONITOR: MonitorExecutor(),
            IntentType.FILE_OPERATION: FileExecutor(),
            IntentType.BROWSER_CONTROL: BrowserExecutor(),
            IntentType.EMAIL_OPERATION: EmailExecutor(),
            IntentType.CALENDAR_OPERATION: CalendarExecutor(),
            IntentType.TODO_MANAGEMENT: TodoExecutor(),
            IntentType.DEVELOPER_TOOLS: DeveloperExecutor(),
            IntentType.AUTOMATION_RULE: AutomationExecutor(),
            IntentType.VOICE_CONTROL: VoiceExecutor(),
            IntentType.SECURITY_CONTROL: SecurityExecutor(),
            IntentType.SEARCH_OPERATION: FileExecutor(),  # Search handled by FileExecutor
            IntentType.SCHEDULE_TASK: AutomationExecutor(),  # Scheduling handled by AutomationExecutor
            IntentType.COMMUNICATION: CommunicationExecutor(),  # Communication platforms
        }
        
        self.running = False
        logger.info("AI Assistant initialized successfully")
    
    def start(self):
        """Start the AI Assistant"""
        self.running = True
        logger.info("AI Assistant started")
        
        print("🤖 AI Assistant is ready!")
        print("Say 'exit' or 'quit' to stop the assistant")
        print("=" * 50)
        
        try:
            while self.running:
                self._process_voice_input()
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the AI Assistant"""
        self.running = False
        
        # Cleanup plugins
        if hasattr(self, 'plugin_manager'):
            self.plugin_manager.cleanup_all()
        
        logger.info("AI Assistant stopped")
    
    def _process_voice_input(self):
        """Process voice input and execute commands"""
        try:
            # Listen for voice input
            print("\n🎤 Listening...")
            voice_text = self.speech_handler.listen_for_speech()
            
            if not voice_text:
                return
            
            print(f"📝 You said: {voice_text}")
            
            # Check for exit commands
            if voice_text.lower() in ['exit', 'quit', 'stop', 'goodbye']:
                self.running = False
                return
            
            # Process the command
            self._process_command(voice_text)
            
        except Exception as e:
            logger.error(f"Error processing voice input: {e}")
            self.speech_handler.speak("Sorry, I encountered an error processing your request.")
    
    def _process_command(self, command_text: str):
        """Process a text command"""
        try:
            # Parse intent using LLM
            intent_data = self.llm_handler.parse_intent(command_text)
            
            if not intent_data:
                self.speech_handler.speak("I didn't understand that command.")
                return
            
            intent_type = intent_data.get('intent')
            print(f"🎯 Intent: {intent_type}")
            
            # Check permissions
            if not self.permission_manager.check_permission(intent_data):
                self.speech_handler.speak("I don't have permission to execute that command.")
                return
            
            # Execute the intent
            success, message = self._execute_intent(intent_data)
            
            # Provide feedback
            if success:
                print(f"✅ {message}")
                self.speech_handler.speak(message)
            else:
                print(f"❌ {message}")
                self.speech_handler.speak(f"Error: {message}")
                
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            self.speech_handler.speak("Sorry, I encountered an error processing your command.")
    
    def _execute_intent(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute an intent using the appropriate executor or plugin"""
        intent_type = intent_data.get('intent')
        
        # Try plugins first
        try:
            success, message = self.plugin_manager.execute_plugin(intent_type, intent_data)
            if success:
                return success, message
        except Exception as e:
            logger.debug(f"Plugin execution failed: {e}")
        
        # Fall back to built-in executors
        if intent_type not in self.executors:
            return False, f"No executor available for intent: {intent_type}"
        
        executor = self.executors[intent_type]
        return executor.execute(intent_data)
    
    def process_text_command(self, command: str) -> Tuple[bool, str]:
        """Process a text command directly (for testing/CLI)"""
        try:
            intent_data = self.llm_handler.parse_intent(command)
            if not intent_data:
                return False, "Could not parse command"
            
            if not self.permission_manager.check_permission(intent_data):
                return False, "Permission denied"
            
            return self._execute_intent(intent_data)
        
        except Exception as e:
            logger.error(f"Error processing text command: {e}")
            return False, f"Error: {str(e)}"
    
    def get_plugin_info(self) -> List[Dict[str, Any]]:
        """Get information about loaded plugins"""
        if hasattr(self, 'plugin_manager'):
            return self.plugin_manager.list_plugins()
        return []

def main():
    """Main entry point"""
    try:
        assistant = AIAssistant()
        assistant.start()
    except Exception as e:
        logger.error(f"Failed to start AI Assistant: {e}")
        print(f"❌ Failed to start AI Assistant: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()