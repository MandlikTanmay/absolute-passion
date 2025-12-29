import subprocess
import psutil
import time
import logging
from typing import Dict, Any, Tuple, List
from pathlib import Path
import json
from .base_executor import BaseExecutor
from config.settings import APP_ALIASES_FILE, MAX_RETRY_ATTEMPTS

logger = logging.getLogger(__name__)

class AppExecutor(BaseExecutor):
    """Executor for application control operations"""
    
    def __init__(self):
        super().__init__()
        self.app_aliases = self._load_app_aliases()
    
    def _load_app_aliases(self) -> Dict[str, str]:
        """Load application aliases from config"""
        try:
            if APP_ALIASES_FILE.exists():
                return json.loads(APP_ALIASES_FILE.read_text())
            return {}
        except Exception as e:
            logger.error(f"Failed to load app aliases: {e}")
            return {}
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute application control intent"""
        intent_type = intent_data.get("intent")
        
        try:
            if intent_type == "app_launch":
                return self._launch_app(intent_data)
            elif intent_type == "app_close":
                return self._close_app(intent_data)
            elif intent_type == "window_control":
                return self._control_window(intent_data)
            else:
                return False, f"Unsupported app intent: {intent_type}"
        
        except Exception as e:
            logger.error(f"App executor error: {e}")
            return False, f"Execution failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, "App operation completed")
    
    def _launch_app(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Launch an application"""
        app_name = intent_data.get("application", "").lower()
        arguments = intent_data.get("arguments", [])
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would launch {app_name}"
        
        # Get executable path
        executable = self._resolve_app_path(app_name)
        if not executable:
            return False, f"Application not found: {app_name}"
        
        try:
            # Build command
            cmd = [executable] + arguments
            
            # Launch application
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            
            # Wait briefly to check if launch was successful
            time.sleep(1)
            if process.poll() is None:
                return True, f"Successfully launched {app_name}"
            else:
                return False, f"Failed to launch {app_name} - process exited immediately"
        
        except FileNotFoundError:
            return False, f"Executable not found: {executable}"
        except Exception as e:
            return False, f"Failed to launch {app_name}: {str(e)}"
    
    def _close_app(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Close an application"""
        app_name = intent_data.get("application", "").lower()
        force = intent_data.get("force", False)
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would close {app_name}"
        
        # Find running processes
        processes = self._find_processes(app_name)
        if not processes:
            return False, f"No running processes found for: {app_name}"
        
        closed_count = 0
        for process in processes:
            try:
                if force:
                    process.kill()
                else:
                    process.terminate()
                
                # Wait for process to close
                try:
                    process.wait(timeout=5)
                    closed_count += 1
                except psutil.TimeoutExpired:
                    if not force:
                        # Try force kill if terminate failed
                        process.kill()
                        closed_count += 1
                
            except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                logger.warning(f"Could not close process {process.pid}: {e}")
        
        if closed_count > 0:
            return True, f"Closed {closed_count} instance(s) of {app_name}"
        else:
            return False, f"Failed to close any instances of {app_name}"
    
    def _control_window(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Control window operations"""
        action = intent_data.get("action")
        app_name = intent_data.get("application", "").lower()
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would {action} window for {app_name}"
        
        try:
            import pygetwindow as gw
            
            # Find windows by title containing app name
            windows = [w for w in gw.getAllWindows() if app_name in w.title.lower()]
            
            if not windows:
                return False, f"No windows found for: {app_name}"
            
            window = windows[0]  # Use first matching window
            
            if action == "minimize":
                window.minimize()
            elif action == "maximize":
                window.maximize()
            elif action == "restore":
                window.restore()
            elif action == "close":
                window.close()
            elif action == "switch_to":
                window.activate()
            elif action == "move":
                coords = intent_data.get("coordinates", {})
                if coords:
                    window.moveTo(coords.get("x", 0), coords.get("y", 0))
            elif action == "resize":
                size = intent_data.get("size", {})
                if size:
                    window.resizeTo(size.get("width", 800), size.get("height", 600))
            else:
                return False, f"Unsupported window action: {action}"
            
            return True, f"Successfully performed {action} on {app_name} window"
        
        except ImportError:
            return False, "Window control requires pygetwindow package"
        except Exception as e:
            return False, f"Window control failed: {str(e)}"
    
    def _resolve_app_path(self, app_name: str) -> str:
        """Resolve application name to executable path"""
        # Check aliases first
        if app_name in self.app_aliases:
            return self.app_aliases[app_name]
        
        # Common Windows applications
        common_paths = {
            "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
            "firefox": "C:\\Program Files\\Mozilla Firefox\\firefox.exe",
            "edge": "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "cmd": "cmd.exe",
            "powershell": "powershell.exe"
        }
        
        if app_name in common_paths:
            path = common_paths[app_name]
            if Path(path).exists() or app_name in ["notepad", "calc", "cmd", "powershell"]:
                return path
        
        # Try as direct executable name
        return app_name + ".exe" if not app_name.endswith(".exe") else app_name
    
    def _find_processes(self, app_name: str) -> List[psutil.Process]:
        """Find running processes by name"""
        processes = []
        
        # Get executable name from aliases or use app_name
        executable = self.app_aliases.get(app_name, app_name)
        if not executable.endswith(".exe"):
            executable += ".exe"
        
        for process in psutil.process_iter(['pid', 'name']):
            try:
                if process.info['name'].lower() == executable.lower():
                    processes.append(process)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return processes
    
    def get_running_apps(self) -> List[Dict[str, Any]]:
        """Get list of running applications"""
        apps = []
        for process in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                apps.append({
                    "pid": process.info['pid'],
                    "name": process.info['name'],
                    "memory_mb": process.info['memory_info'].rss / 1024 / 1024
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return sorted(apps, key=lambda x: x['memory_mb'], reverse=True)