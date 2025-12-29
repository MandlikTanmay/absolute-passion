import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
from pathlib import Path
import json
from datetime import datetime
from config.settings import ACTION_LOG_FILE

logger = logging.getLogger(__name__)

class BaseExecutor(ABC):
    """Base class for all intent executors"""
    
    def __init__(self):
        self.action_log = ACTION_LOG_FILE
        self._ensure_log_file()
    
    def _ensure_log_file(self):
        """Ensure action log file exists"""
        self.action_log.parent.mkdir(exist_ok=True)
        if not self.action_log.exists():
            self.action_log.write_text("[]")
    
    @abstractmethod
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute the intent and return (success, message)"""
        pass
    
    def log_action(self, intent_data: Dict[str, Any], success: bool, message: str):
        """Log action to action log file"""
        try:
            # Read existing logs
            logs = []
            if self.action_log.exists():
                try:
                    logs = json.loads(self.action_log.read_text())
                except json.JSONDecodeError:
                    logs = []
            
            # Add new log entry
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "intent": intent_data.get("intent"),
                "success": success,
                "message": message,
                "details": intent_data
            }
            logs.append(log_entry)
            
            # Keep only last 1000 entries
            if len(logs) > 1000:
                logs = logs[-1000:]
            
            # Write back to file
            self.action_log.write_text(json.dumps(logs, indent=2))
            
        except Exception as e:
            logger.error(f"Failed to log action: {e}")
    
    def dry_run_check(self, intent_data: Dict[str, Any]) -> bool:
        """Check if this is a dry run"""
        return intent_data.get("dry_run", False)
    
    def validate_required_fields(self, intent_data: Dict[str, Any], required_fields: list) -> Tuple[bool, str]:
        """Validate that all required fields are present"""
        for field in required_fields:
            if field not in intent_data or not intent_data[field]:
                return False, f"Missing required field: {field}"
        return True, "All required fields present"