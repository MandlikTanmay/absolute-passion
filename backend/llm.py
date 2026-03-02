import json
import logging
from typing import Dict, Any, Optional
from openai import OpenAI
from config.settings import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)

class LLMHandler:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY != "your-api-key-here" else None
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        return """You are a Windows desktop assistant. You MUST respond ONLY with valid JSON.

Available intents:
- app_launch: Open applications
- app_close: Close applications  
- window_control: Control windows (minimize/maximize/move/resize)
- system_control: System operations (shutdown/restart/sleep/lock)
- file_operation: File/folder operations (create/delete/move/copy/compress/extract/read/organize)
- browser_control: Browser automation (open URLs/search/tabs)
- email_operation: Email management (send/read/reply/search)
- developer_tools: Development tasks (git/terminal/code/create_project)
- calendar_operation: Calendar management (create_event/delete_event/list_events/set_reminder)
- todo_management: Task management (add_task/complete_task/delete_task/list_tasks/set_priority)
- schedule_task: Schedule future tasks with specific times
- automation_rule: Create automation rules with triggers and actions
- system_monitor: Monitor system resources (cpu/memory/disk/battery/processes/temperature)
- search_operation: Search files/web/email with queries
- communication: Messaging platforms (slack/teams/discord/telegram)
- voice_control: Voice settings (wake_word/language/continuous_listening)
- security_control: Security operations (undo/dry_run/permissions/whitelist)
- unknown: Unrecognized commands

CRITICAL RULES:
- Output ONLY valid JSON, no explanations
- Destructive actions MUST set "requires_confirmation": true
- File operations (delete/move) require confirmation
- System operations (shutdown/restart) require confirmation
- Use "dry_run": true for testing
- Map app names to standard aliases

Destructive actions requiring confirmation:
- system_control (shutdown/restart/hibernate)
- file_operation (delete/move operations)
- security_control (admin operations)

Example responses:

App launch: {"intent": "app_launch", "application": "chrome"}
Window control: {"intent": "window_control", "action": "minimize", "application": "chrome"}
File delete: {"intent": "file_operation", "operation": "delete", "source_path": "C:\\temp\\file.txt", "requires_confirmation": true}
Browser: {"intent": "browser_control", "action": "open_url", "url": "https://google.com"}
Email: {"intent": "email_operation", "action": "send", "to": ["user@example.com"], "subject": "Test", "body": "Hello"}
Calendar: {"intent": "calendar_operation", "action": "create_event", "title": "Meeting", "start_time": "2024-01-15T10:00:00"}
Todo: {"intent": "todo_management", "action": "add_task", "title": "Buy groceries", "priority": "medium"}
System: {"intent": "system_control", "action": "shutdown", "requires_confirmation": true}
Developer: {"intent": "developer_tools", "action": "git_commit", "command": "Initial commit"}
Search: {"intent": "search_operation", "query": "python files", "search_type": "file", "location": "C:\\Projects"}
Monitor: {"intent": "system_monitor", "action": "cpu_usage", "alert": true}
Voice: {"intent": "voice_control", "action": "enable_wake_word", "wake_word": "assistant"}
Security: {"intent": "security_control", "action": "undo_last", "requires_confirmation": true}
Schedule: {"intent": "schedule_task", "task_type": "reminder", "schedule_time": "2024-01-15T14:30:00", "description": "Call client"}
Automation: {"intent": "automation_rule", "rule_name": "morning_routine", "trigger": {"type": "time", "value": "08:00"}, "actions": [{"type": "app_launch", "app": "outlook"}]}
Communication: {"intent": "communication", "platform": "slack", "action": "send", "message": "Hello team", "recipient": "#general"}
Unknown: {"intent": "unknown", "message": "Command not recognized"}

Always validate required fields for each intent type."""

    def parse_intent(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Process user command and return structured intent"""
        if not self.client:
            # Fallback for demo without API key
            return self._fallback_processing(user_input)
        
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_input}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content.strip()
            logger.info(f"LLM response: {content}")
            
            # Parse JSON response
            try:
                intent_data = json.loads(content)
                return intent_data
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from LLM: {e}")
                return {"intent": "unknown", "message": "Invalid response format"}
                
        except Exception as e:
            logger.error(f"LLM processing error: {e}")
            return {"intent": "unknown", "message": "Processing error"}
    
    def process_command(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Legacy method for backward compatibility"""
        return self.parse_intent(user_input)
    
    def _fallback_processing(self, user_input: str) -> Dict[str, Any]:
        """Simple fallback processing without LLM"""
        user_input = user_input.lower().strip()
        
        # Greetings
        if user_input in ["hello", "hi", "hey", "greetings"]:
            return {"intent": "unknown", "message": "Hello! How can I help you today?"}
        
        # Direct app names (without "open" keyword)
        app_map = {
            "chrome": "chrome", "browser": "chrome", "google chrome": "chrome",
            "youtube": "chrome", "google": "chrome",
            "notepad": "notepad", "calculator": "calculator", "calc": "calculator",
            "vscode": "vscode", "vs code": "vscode", "code": "vscode"
        }
        
        for keyword, app in app_map.items():
            if keyword == user_input or keyword in user_input:
                # If it's a website, open in browser
                if keyword in ["youtube", "google"]:
                    url = f"https://www.{keyword}.com"
                    return {"intent": "browser_control", "action": "open_url", "url": url, "requires_confirmation": False}
                # Otherwise launch app
                return {"intent": "app_launch", "application": app, "requires_confirmation": False}
        
        # App launch patterns with keywords
        if any(phrase in user_input for phrase in ["open", "launch", "start"]):
            if "chrome" in user_input or "browser" in user_input:
                return {"intent": "app_launch", "application": "chrome", "requires_confirmation": False}
            elif "vscode" in user_input or "vs code" in user_input:
                return {"intent": "app_launch", "application": "vscode", "requires_confirmation": False}
            elif "notepad" in user_input:
                return {"intent": "app_launch", "application": "notepad", "requires_confirmation": False}
            elif "calculator" in user_input or "calc" in user_input:
                return {"intent": "app_launch", "application": "calculator", "requires_confirmation": False}
            elif "youtube" in user_input:
                return {"intent": "browser_control", "action": "open_url", "url": "https://www.youtube.com", "requires_confirmation": False}
            elif "google" in user_input:
                return {"intent": "browser_control", "action": "open_url", "url": "https://www.google.com", "requires_confirmation": False}
        
        # Code generation patterns
        if "write code" in user_input or "python code" in user_input:
            if "addition" in user_input or "2 + 2" in user_input:
                return {
                    "intent": "code_generation",
                    "application": "vscode",
                    "language": "python",
                    "filename": "addition.py",
                    "code": "a = 2 + 2\nprint(a)",
                    "requires_confirmation": False
                }
        
        # System control patterns
        if "shutdown" in user_input:
            return {"intent": "system_control", "action": "shutdown", "requires_confirmation": True}
        elif "restart" in user_input:
            return {"intent": "system_control", "action": "restart", "requires_confirmation": True}
        elif "sleep" in user_input:
            return {"intent": "system_control", "action": "sleep", "requires_confirmation": True}
        elif "lock" in user_input:
            return {"intent": "system_control", "action": "lock", "requires_confirmation": True}
        
        # File operations
        if "search" in user_input and "file" in user_input:
            return {"intent": "search_operation", "query": "*", "search_type": "file", "location": "."}
        
        # System monitoring
        if "cpu" in user_input or "memory" in user_input or "disk" in user_input:
            metric = "cpu" if "cpu" in user_input else "memory" if "memory" in user_input else "disk"
            return {"intent": "system_monitor", "action": f"{metric}_usage"}
        
        # Todo management
        if "add task" in user_input or "todo" in user_input:
            return {"intent": "todo_management", "action": "add_task", "title": "New task", "priority": "medium"}
        
        # Calendar operations
        if "calendar" in user_input or "event" in user_input:
            return {"intent": "calendar_operation", "action": "list_events"}
        
        # App close patterns
        if "close" in user_input:
            if "chrome" in user_input:
                return {"intent": "app_close", "application": "chrome", "requires_confirmation": False}
            elif "vscode" in user_input:
                return {"intent": "app_close", "application": "vscode", "requires_confirmation": False}
        
        return {"intent": "unknown", "message": "Command not recognized"}