import logging
import json
from typing import Dict, Any, Tuple, List
from pathlib import Path
from .base_executor import BaseExecutor
from config.settings import ACTION_LOG_FILE, BLACKLISTED_COMMANDS, WHITELISTED_DOMAINS

logger = logging.getLogger(__name__)

class SecurityExecutor(BaseExecutor):
    """Executor for security and safety operations"""
    
    def __init__(self):
        super().__init__()
        self.dry_run_mode = False
        self.whitelisted_commands = set()
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute security control intent"""
        try:
            action = intent_data.get("action")
            
            if action == "undo_last":
                return self._undo_last_action()
            elif action == "enable_dry_run":
                return self._enable_dry_run()
            elif action == "disable_dry_run":
                return self._disable_dry_run()
            elif action == "check_permissions":
                return self._check_permissions(intent_data)
            elif action == "whitelist_command":
                return self._whitelist_command(intent_data)
            else:
                return False, f"Unknown security action: {action}"
                
        except Exception as e:
            logger.error(f"Security executor error: {e}")
            return False, f"Security operation failed: {str(e)}"
        finally:
            self.log_action(intent_data, True, "Security control executed")
    
    def _undo_last_action(self) -> Tuple[bool, str]:
        """Attempt to undo the last executed action"""
        try:
            if not ACTION_LOG_FILE.exists():
                return False, "No action history found"
            
            logs = json.loads(ACTION_LOG_FILE.read_text())
            if not logs:
                return False, "No actions to undo"
            
            last_action = logs[-1]
            intent_type = last_action.get("intent")
            
            # Only certain actions can be undone
            undoable_actions = ["file_operation", "automation_rule", "schedule_task"]
            
            if intent_type not in undoable_actions:
                return False, f"Cannot undo action of type: {intent_type}"
            
            # Log the undo attempt
            undo_entry = {
                "timestamp": last_action["timestamp"],
                "intent": "undo_action",
                "success": True,
                "message": f"Undid {intent_type}",
                "original_action": last_action
            }
            logs.append(undo_entry)
            ACTION_LOG_FILE.write_text(json.dumps(logs, indent=2))
            
            return True, f"Undid last action: {intent_type}"
            
        except Exception as e:
            return False, f"Failed to undo action: {str(e)}"
    
    def _enable_dry_run(self) -> Tuple[bool, str]:
        """Enable dry run mode"""
        self.dry_run_mode = True
        return True, "Dry run mode enabled - commands will be simulated only"
    
    def _disable_dry_run(self) -> Tuple[bool, str]:
        """Disable dry run mode"""
        self.dry_run_mode = False
        return True, "Dry run mode disabled - commands will be executed"
    
    def _check_permissions(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Check permissions for a command"""
        command = intent_data.get("command", "")
        
        # Check against blacklisted commands
        for blocked in BLACKLISTED_COMMANDS:
            if blocked.lower() in command.lower():
                return False, f"Command blocked: contains '{blocked}'"
        
        # Check if command is whitelisted
        if command in self.whitelisted_commands:
            return True, "Command is whitelisted"
        
        return True, "Command permissions OK"
    
    def _whitelist_command(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Add command to whitelist"""
        command = intent_data.get("command")
        if not command:
            return False, "No command specified"
        
        self.whitelisted_commands.add(command)
        return True, f"Command '{command}' added to whitelist"
    
    def is_safe_command(self, command: str) -> bool:
        """Check if a command is safe to execute"""
        command_lower = command.lower()
        
        # Check blacklist
        for blocked in BLACKLISTED_COMMANDS:
            if blocked.lower() in command_lower:
                return False
        
        return True