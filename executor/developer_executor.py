import subprocess
import logging
from typing import Dict, Any, Tuple
from pathlib import Path
from .base_executor import BaseExecutor
from config.settings import DEFAULT_CODE_EDITOR, DEFAULT_TERMINAL, GIT_TIMEOUT

logger = logging.getLogger(__name__)

class DeveloperExecutor(BaseExecutor):
    """Executor for developer tools and operations"""
    
    def __init__(self):
        super().__init__()
        self.editor_map = {
            "vscode": "code",
            "pycharm": "pycharm",
            "notepad++": "notepad++",
            "sublime": "subl"
        }
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute developer tools intent"""
        action = intent_data.get("action")
        
        try:
            if action == "create_project":
                return self._create_project(intent_data)
            elif action == "run_code":
                return self._run_code(intent_data)
            elif action == "git_clone":
                return self._git_clone(intent_data)
            elif action == "git_commit":
                return self._git_commit(intent_data)
            elif action == "git_push":
                return self._git_push(intent_data)
            elif action == "git_pull":
                return self._git_pull(intent_data)
            elif action == "terminal_command":
                return self._terminal_command(intent_data)
            else:
                return False, f"Unsupported developer action: {action}"
        
        except Exception as e:
            logger.error(f"Developer executor error: {e}")
            return False, f"Developer operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Developer action {action} completed")
    
    def _create_project(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Create a new project structure"""
        project_name = intent_data.get("project_name")
        language = intent_data.get("language", "python")
        project_path = intent_data.get("project_path", ".")
        
        if not project_name:
            return False, "Project name required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would create project {project_name}"
        
        try:
            base_path = Path(project_path) / project_name
            base_path.mkdir(parents=True, exist_ok=True)
            
            if language.lower() == "python":
                (base_path / "src").mkdir(exist_ok=True)
                (base_path / "tests").mkdir(exist_ok=True)
                (base_path / "README.md").write_text(f"# {project_name}\n")
                (base_path / "requirements.txt").write_text("")
                (base_path / ".gitignore").write_text("__pycache__/\n*.pyc\nvenv/\n.env\n")
            
            # Open in editor
            editor = self.editor_map.get(DEFAULT_CODE_EDITOR, "code")
            subprocess.Popen([editor, str(base_path)], 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
            
            return True, f"Created project {project_name} at {base_path}"
        
        except Exception as e:
            return False, f"Failed to create project: {str(e)}"
    
    def _run_code(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Run code file"""
        file_path = intent_data.get("file_path")
        language = intent_data.get("language", "python")
        
        if not file_path:
            return False, "File path required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would run {file_path}"
        
        try:
            if language.lower() == "python":
                result = subprocess.run(
                    ["python", file_path],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    return True, f"Output:\n{result.stdout}"
                else:
                    return False, f"Error:\n{result.stderr}"
            else:
                return False, f"Unsupported language: {language}"
        
        except subprocess.TimeoutExpired:
            return False, "Execution timeout"
        except Exception as e:
            return False, f"Failed to run code: {str(e)}"
    
    def _git_clone(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Clone a git repository"""
        repository_url = intent_data.get("repository_url")
        destination = intent_data.get("destination", ".")
        
        if not repository_url:
            return False, "Repository URL required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would clone {repository_url}"
        
        try:
            result = subprocess.run(
                ["git", "clone", repository_url, destination],
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT
            )
            
            if result.returncode == 0:
                return True, f"Cloned repository to {destination}"
            else:
                return False, f"Git clone failed: {result.stderr}"
        
        except subprocess.TimeoutExpired:
            return False, "Git clone timeout"
        except FileNotFoundError:
            return False, "Git not installed"
        except Exception as e:
            return False, f"Failed to clone: {str(e)}"
    
    def _git_commit(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Commit changes to git"""
        message = intent_data.get("message", "Update")
        repository_path = intent_data.get("repository_path", ".")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would commit with message '{message}'"
        
        try:
            # Add all changes
            subprocess.run(
                ["git", "add", "."],
                cwd=repository_path,
                check=True,
                capture_output=True
            )
            
            # Commit
            result = subprocess.run(
                ["git", "commit", "-m", message],
                cwd=repository_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, f"Committed: {message}"
            else:
                return False, f"Commit failed: {result.stderr}"
        
        except FileNotFoundError:
            return False, "Git not installed"
        except Exception as e:
            return False, f"Failed to commit: {str(e)}"
    
    def _git_push(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Push changes to remote"""
        repository_path = intent_data.get("repository_path", ".")
        branch = intent_data.get("branch", "main")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would push to {branch}"
        
        try:
            result = subprocess.run(
                ["git", "push", "origin", branch],
                cwd=repository_path,
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT
            )
            
            if result.returncode == 0:
                return True, f"Pushed to {branch}"
            else:
                return False, f"Push failed: {result.stderr}"
        
        except subprocess.TimeoutExpired:
            return False, "Git push timeout"
        except FileNotFoundError:
            return False, "Git not installed"
        except Exception as e:
            return False, f"Failed to push: {str(e)}"
    
    def _git_pull(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Pull changes from remote"""
        repository_path = intent_data.get("repository_path", ".")
        
        if self.dry_run_check(intent_data):
            return True, "DRY RUN: Would pull from remote"
        
        try:
            result = subprocess.run(
                ["git", "pull"],
                cwd=repository_path,
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT
            )
            
            if result.returncode == 0:
                return True, "Pulled latest changes"
            else:
                return False, f"Pull failed: {result.stderr}"
        
        except subprocess.TimeoutExpired:
            return False, "Git pull timeout"
        except FileNotFoundError:
            return False, "Git not installed"
        except Exception as e:
            return False, f"Failed to pull: {str(e)}"
    
    def _terminal_command(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute terminal command (with safety checks)"""
        command = intent_data.get("command")
        working_dir = intent_data.get("working_dir", ".")
        
        if not command:
            return False, "Command required"
        
        # Safety check - block dangerous commands
        from config.settings import BLACKLISTED_COMMANDS
        if any(blocked in command.lower() for blocked in BLACKLISTED_COMMANDS):
            return False, "Command blocked for safety"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute '{command}'"
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=working_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return True, f"Output:\n{result.stdout}"
            else:
                return False, f"Error:\n{result.stderr}"
        
        except subprocess.TimeoutExpired:
            return False, "Command timeout"
        except Exception as e:
            return False, f"Failed to execute: {str(e)}"
