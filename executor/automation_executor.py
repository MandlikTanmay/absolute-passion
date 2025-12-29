import json
import logging
from typing import Dict, Any, Tuple, List
from datetime import datetime, timedelta
from pathlib import Path
from .base_executor import BaseExecutor
from config.settings import AUTOMATION_RULES_FILE, SCHEDULED_TASKS_FILE, MAX_AUTOMATION_RULES

logger = logging.getLogger(__name__)

class AutomationExecutor(BaseExecutor):
    """Executor for automation rules and scheduled tasks"""
    
    def __init__(self):
        super().__init__()
        self.rules = self._load_rules()
        self.tasks = self._load_tasks()
    
    def _load_rules(self) -> List[Dict[str, Any]]:
        """Load automation rules from file"""
        try:
            if AUTOMATION_RULES_FILE.exists():
                return json.loads(AUTOMATION_RULES_FILE.read_text())
            return []
        except Exception as e:
            logger.error(f"Failed to load rules: {e}")
            return []
    
    def _save_rules(self):
        """Save automation rules to file"""
        try:
            AUTOMATION_RULES_FILE.parent.mkdir(exist_ok=True)
            AUTOMATION_RULES_FILE.write_text(json.dumps(self.rules, indent=2))
        except Exception as e:
            logger.error(f"Failed to save rules: {e}")
    
    def _load_tasks(self) -> List[Dict[str, Any]]:
        """Load scheduled tasks from file"""
        try:
            if SCHEDULED_TASKS_FILE.exists():
                return json.loads(SCHEDULED_TASKS_FILE.read_text())
            return []
        except Exception as e:
            logger.error(f"Failed to load tasks: {e}")
            return []
    
    def _save_tasks(self):
        """Save scheduled tasks to file"""
        try:
            SCHEDULED_TASKS_FILE.parent.mkdir(exist_ok=True)
            SCHEDULED_TASKS_FILE.write_text(json.dumps(self.tasks, indent=2))
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute automation intent"""
        intent_type = intent_data.get("intent")
        
        try:
            if intent_type == "automation_rule":
                return self._manage_rule(intent_data)
            elif intent_type == "schedule_task":
                return self._schedule_task(intent_data)
            else:
                return False, f"Unsupported automation intent: {intent_type}"
        
        except Exception as e:
            logger.error(f"Automation executor error: {e}")
            return False, f"Automation operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, "Automation operation completed")
    
    def _manage_rule(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Create or manage automation rule"""
        rule_name = intent_data.get("rule_name")
        trigger = intent_data.get("trigger")
        actions = intent_data.get("actions")
        enabled = intent_data.get("enabled", True)
        
        if not rule_name or not trigger or not actions:
            return False, "Rule name, trigger, and actions required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would create rule '{rule_name}'"
        
        if len(self.rules) >= MAX_AUTOMATION_RULES:
            return False, f"Maximum rules limit reached ({MAX_AUTOMATION_RULES})"
        
        # Create rule
        rule = {
            "name": rule_name,
            "trigger": trigger,
            "actions": actions,
            "enabled": enabled,
            "created_at": datetime.now().isoformat(),
            "last_executed": None,
            "execution_count": 0
        }
        
        # Check if rule exists
        existing_idx = next((i for i, r in enumerate(self.rules) if r["name"] == rule_name), None)
        
        if existing_idx is not None:
            self.rules[existing_idx] = rule
            self._save_rules()
            return True, f"Updated rule '{rule_name}'"
        else:
            self.rules.append(rule)
            self._save_rules()
            return True, f"Created rule '{rule_name}'"
    
    def _schedule_task(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Schedule a task"""
        task_type = intent_data.get("task_type")
        schedule_time = intent_data.get("schedule_time")
        description = intent_data.get("description")
        recurring = intent_data.get("recurring", False)
        
        if not task_type or not schedule_time or not description:
            return False, "Task type, schedule time, and description required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would schedule task '{description}'"
        
        # Parse schedule time if string
        if isinstance(schedule_time, str):
            try:
                schedule_time = datetime.fromisoformat(schedule_time)
            except ValueError:
                return False, "Invalid schedule time format"
        
        # Create task
        task = {
            "type": task_type,
            "description": description,
            "schedule_time": schedule_time.isoformat() if isinstance(schedule_time, datetime) else schedule_time,
            "recurring": recurring,
            "completed": False,
            "created_at": datetime.now().isoformat()
        }
        
        self.tasks.append(task)
        self._save_tasks()
        
        return True, f"Scheduled task: {description}"
    
    def get_active_rules(self) -> List[Dict[str, Any]]:
        """Get all active automation rules"""
        return [r for r in self.rules if r.get("enabled", True)]
    
    def get_pending_tasks(self) -> List[Dict[str, Any]]:
        """Get all pending scheduled tasks"""
        now = datetime.now()
        pending = []
        
        for task in self.tasks:
            if not task.get("completed", False):
                schedule_time = datetime.fromisoformat(task["schedule_time"])
                if schedule_time <= now:
                    pending.append(task)
        
        return pending
    
    def execute_rule(self, rule_name: str) -> Tuple[bool, str]:
        """Execute a specific automation rule"""
        rule = next((r for r in self.rules if r["name"] == rule_name), None)
        
        if not rule:
            return False, f"Rule not found: {rule_name}"
        
        if not rule.get("enabled", True):
            return False, f"Rule is disabled: {rule_name}"
        
        try:
            # Execute actions
            results = []
            for action in rule["actions"]:
                # Here you would route to appropriate executor
                results.append(f"Executed: {action}")
            
            # Update rule stats
            rule["last_executed"] = datetime.now().isoformat()
            rule["execution_count"] = rule.get("execution_count", 0) + 1
            self._save_rules()
            
            return True, f"Executed rule '{rule_name}': {', '.join(results)}"
        
        except Exception as e:
            return False, f"Rule execution failed: {str(e)}"
    
    def delete_rule(self, rule_name: str) -> Tuple[bool, str]:
        """Delete an automation rule"""
        initial_count = len(self.rules)
        self.rules = [r for r in self.rules if r["name"] != rule_name]
        
        if len(self.rules) < initial_count:
            self._save_rules()
            return True, f"Deleted rule '{rule_name}'"
        else:
            return False, f"Rule not found: {rule_name}"
    
    def complete_task(self, task_description: str) -> Tuple[bool, str]:
        """Mark a task as completed"""
        for task in self.tasks:
            if task["description"] == task_description:
                task["completed"] = True
                task["completed_at"] = datetime.now().isoformat()
                self._save_tasks()
                return True, f"Completed task: {task_description}"
        
        return False, f"Task not found: {task_description}"
