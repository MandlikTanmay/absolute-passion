import logging
import json
from datetime import datetime
from typing import Dict, Any, Tuple, List
from pathlib import Path
from .base_executor import BaseExecutor
from config.settings import DATA_DIR, TODO_MAX_TASKS

logger = logging.getLogger(__name__)

class TodoExecutor(BaseExecutor):
    """Executor for todo/task management operations"""
    
    def __init__(self):
        super().__init__()
        self.todo_file = DATA_DIR / "todos.json"
        self._ensure_todo_file()
    
    def _ensure_todo_file(self):
        """Ensure todo file exists"""
        if not self.todo_file.exists():
            self.todo_file.write_text("[]")
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute todo management intent"""
        action = intent_data.get("action")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute todo action {action}"
        
        try:
            if action == "add_task":
                return self._add_task(intent_data)
            elif action == "complete_task":
                return self._complete_task(intent_data)
            elif action == "delete_task":
                return self._delete_task(intent_data)
            elif action == "list_tasks":
                return self._list_tasks(intent_data)
            elif action == "set_priority":
                return self._set_priority(intent_data)
            else:
                return False, f"Unsupported todo action: {action}"
        
        except Exception as e:
            logger.error(f"Todo executor error: {e}")
            return False, f"Todo operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Todo action {action} executed")
    
    def _load_todos(self) -> List[Dict[str, Any]]:
        """Load todos from file"""
        try:
            return json.loads(self.todo_file.read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _save_todos(self, todos: List[Dict[str, Any]]) -> bool:
        """Save todos to file"""
        try:
            self.todo_file.write_text(json.dumps(todos, indent=2, default=str))
            return True
        except Exception as e:
            logger.error(f"Failed to save todos: {e}")
            return False
    
    def _generate_task_id(self, todos: List[Dict[str, Any]]) -> str:
        """Generate unique task ID"""
        existing_ids = {todo.get("id", "") for todo in todos}
        counter = 1
        while f"task_{counter}" in existing_ids:
            counter += 1
        return f"task_{counter}"
    
    def _add_task(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Add a new task"""
        title = intent_data.get("title", "").strip()
        description = intent_data.get("description", "").strip()
        priority = intent_data.get("priority", "medium").lower()
        due_date = intent_data.get("due_date")
        
        if not title:
            return False, "Task title is required"
        
        if priority not in ["low", "medium", "high"]:
            priority = "medium"
        
        todos = self._load_todos()
        
        if len(todos) >= TODO_MAX_TASKS:
            return False, f"Maximum number of tasks ({TODO_MAX_TASKS}) reached"
        
        # Parse due date if provided
        due_date_str = None
        if due_date:
            if isinstance(due_date, str):
                try:
                    due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
                    due_date_str = due_date.isoformat()
                except ValueError:
                    due_date_str = due_date  # Keep as string if parsing fails
            else:
                due_date_str = due_date.isoformat() if hasattr(due_date, 'isoformat') else str(due_date)
        
        new_task = {
            "id": self._generate_task_id(todos),
            "title": title,
            "description": description,
            "priority": priority,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "due_date": due_date_str,
            "completed_at": None
        }
        
        todos.append(new_task)
        
        if self._save_todos(todos):
            priority_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴"}
            return True, f"Task added: {priority_emoji.get(priority, '⚪')} {title}"
        else:
            return False, "Failed to save task"
    
    def _complete_task(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Mark a task as completed"""
        task_id = intent_data.get("task_id", "").strip()
        title = intent_data.get("title", "").strip()
        
        if not task_id and not title:
            return False, "Task ID or title is required"
        
        todos = self._load_todos()
        task_found = False
        
        for todo in todos:
            if (task_id and todo.get("id") == task_id) or (title and title.lower() in todo.get("title", "").lower()):
                if todo.get("status") == "completed":
                    return True, f"Task '{todo['title']}' is already completed"
                
                todo["status"] = "completed"
                todo["completed_at"] = datetime.now().isoformat()
                task_found = True
                
                if self._save_todos(todos):
                    return True, f"Task completed: ✅ {todo['title']}"
                else:
                    return False, "Failed to save task completion"
        
        if not task_found:
            return False, "Task not found"
    
    def _delete_task(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Delete a task"""
        task_id = intent_data.get("task_id", "").strip()
        title = intent_data.get("title", "").strip()
        
        if not task_id and not title:
            return False, "Task ID or title is required"
        
        todos = self._load_todos()
        original_count = len(todos)
        
        # Filter out the task to delete
        todos = [todo for todo in todos 
                if not ((task_id and todo.get("id") == task_id) or 
                       (title and title.lower() in todo.get("title", "").lower()))]
        
        if len(todos) < original_count:
            if self._save_todos(todos):
                return True, "Task deleted successfully"
            else:
                return False, "Failed to save after deletion"
        else:
            return False, "Task not found"
    
    def _list_tasks(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """List tasks"""
        todos = self._load_todos()
        
        if not todos:
            return True, "No tasks found"
        
        # Filter by status if needed
        status_filter = intent_data.get("status", "all").lower()
        if status_filter != "all":
            todos = [todo for todo in todos if todo.get("status") == status_filter]
        
        # Sort by priority and creation date
        priority_order = {"high": 0, "medium": 1, "low": 2}
        todos.sort(key=lambda x: (
            priority_order.get(x.get("priority", "medium"), 1),
            x.get("created_at", "")
        ))
        
        task_summary = f"Tasks ({len(todos)} total):\\n"
        
        for todo in todos:
            priority_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴"}
            status_emoji = {"completed": "✅", "pending": "⏳"}
            
            priority_icon = priority_emoji.get(todo.get("priority", "medium"), "⚪")
            status_icon = status_emoji.get(todo.get("status", "pending"), "⏳")
            
            title = todo.get("title", "Untitled")
            due_info = ""
            
            if todo.get("due_date"):
                try:
                    due_date = datetime.fromisoformat(todo["due_date"].replace('Z', '+00:00'))
                    due_info = f" (Due: {due_date.strftime('%m/%d')})"
                except:
                    due_info = f" (Due: {todo['due_date']})"
            
            task_summary += f"{status_icon} {priority_icon} {title}{due_info}\\n"
        
        return True, task_summary
    
    def _set_priority(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Set task priority"""
        task_id = intent_data.get("task_id", "").strip()
        title = intent_data.get("title", "").strip()
        priority = intent_data.get("priority", "medium").lower()
        
        if not task_id and not title:
            return False, "Task ID or title is required"
        
        if priority not in ["low", "medium", "high"]:
            return False, "Priority must be low, medium, or high"
        
        todos = self._load_todos()
        task_found = False
        
        for todo in todos:
            if (task_id and todo.get("id") == task_id) or (title and title.lower() in todo.get("title", "").lower()):
                todo["priority"] = priority
                task_found = True
                
                if self._save_todos(todos):
                    priority_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴"}
                    return True, f"Priority updated: {priority_emoji.get(priority)} {todo['title']}"
                else:
                    return False, "Failed to save priority update"
        
        if not task_found:
            return False, "Task not found"
    
    def get_task_statistics(self) -> Dict[str, Any]:
        """Get task statistics"""
        todos = self._load_todos()
        
        stats = {
            "total": len(todos),
            "completed": len([t for t in todos if t.get("status") == "completed"]),
            "pending": len([t for t in todos if t.get("status") == "pending"]),
            "high_priority": len([t for t in todos if t.get("priority") == "high" and t.get("status") == "pending"]),
            "overdue": 0
        }
        
        # Count overdue tasks
        now = datetime.now()
        for todo in todos:
            if todo.get("status") == "pending" and todo.get("due_date"):
                try:
                    due_date = datetime.fromisoformat(todo["due_date"].replace('Z', '+00:00'))
                    if due_date < now:
                        stats["overdue"] += 1
                except:
                    pass
        
        return stats