import subprocess
import logging
import time
from typing import Dict, Any, Tuple
from .base_executor import BaseExecutor

logger = logging.getLogger(__name__)

class SystemExecutor(BaseExecutor):
    """Executor for system control operations"""
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute system control intent"""
        action = intent_data.get("action")
        delay_minutes = intent_data.get("delay_minutes", 0)
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute system action {action}"
        
        try:
            if action == "shutdown":
                return self._shutdown_system(delay_minutes)
            elif action == "restart":
                return self._restart_system(delay_minutes)
            elif action == "sleep":
                return self._sleep_system()
            elif action == "hibernate":
                return self._hibernate_system()
            elif action == "lock":
                return self._lock_system()
            elif action == "logout":
                return self._logout_system()
            elif action == "schedule_shutdown":
                return self._schedule_shutdown(delay_minutes)
            elif action == "cancel_shutdown":
                return self._cancel_shutdown()
            else:
                return False, f"Unsupported system action: {action}"
        
        except Exception as e:
            logger.error(f"System executor error: {e}")
            return False, f"System operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"System action {action} executed")
    
    def _shutdown_system(self, delay_minutes: int = 0) -> Tuple[bool, str]:
        """Shutdown the system"""
        try:
            if delay_minutes > 0:
                delay_seconds = delay_minutes * 60
                subprocess.run([
                    "shutdown", "/s", "/t", str(delay_seconds),
                    "/c", f"System will shutdown in {delay_minutes} minutes"
                ], check=True)
                return True, f"System shutdown scheduled in {delay_minutes} minutes"
            else:
                subprocess.run(["shutdown", "/s", "/t", "0"], check=True)
                return True, "System shutdown initiated"
        
        except subprocess.CalledProcessError as e:
            return False, f"Shutdown failed: {e}"
    
    def _restart_system(self, delay_minutes: int = 0) -> Tuple[bool, str]:
        """Restart the system"""
        try:
            if delay_minutes > 0:
                delay_seconds = delay_minutes * 60
                subprocess.run([
                    "shutdown", "/r", "/t", str(delay_seconds),
                    "/c", f"System will restart in {delay_minutes} minutes"
                ], check=True)
                return True, f"System restart scheduled in {delay_minutes} minutes"
            else:
                subprocess.run(["shutdown", "/r", "/t", "0"], check=True)
                return True, "System restart initiated"
        
        except subprocess.CalledProcessError as e:
            return False, f"Restart failed: {e}"
    
    def _sleep_system(self) -> Tuple[bool, str]:
        """Put system to sleep"""
        try:
            subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], check=True)
            return True, "System sleep initiated"
        
        except subprocess.CalledProcessError as e:
            return False, f"Sleep failed: {e}"
    
    def _hibernate_system(self) -> Tuple[bool, str]:
        """Hibernate the system"""
        try:
            subprocess.run(["shutdown", "/h"], check=True)
            return True, "System hibernation initiated"
        
        except subprocess.CalledProcessError as e:
            return False, f"Hibernation failed: {e}"
    
    def _lock_system(self) -> Tuple[bool, str]:
        """Lock the system"""
        try:
            subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=True)
            return True, "System locked"
        
        except subprocess.CalledProcessError as e:
            return False, f"Lock failed: {e}"
    
    def _logout_system(self) -> Tuple[bool, str]:
        """Logout current user"""
        try:
            subprocess.run(["shutdown", "/l"], check=True)
            return True, "User logout initiated"
        
        except subprocess.CalledProcessError as e:
            return False, f"Logout failed: {e}"
    
    def _schedule_shutdown(self, delay_minutes: int) -> Tuple[bool, str]:
        """Schedule system shutdown"""
        if delay_minutes <= 0:
            return False, "Delay must be greater than 0 minutes"
        
        return self._shutdown_system(delay_minutes)
    
    def _cancel_shutdown(self) -> Tuple[bool, str]:
        """Cancel scheduled shutdown"""
        try:
            subprocess.run(["shutdown", "/a"], check=True)
            return True, "Scheduled shutdown cancelled"
        
        except subprocess.CalledProcessError as e:
            return False, f"Cancel shutdown failed: {e}"
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get basic system information"""
        import platform
        import psutil
        
        try:
            return {
                "platform": platform.platform(),
                "processor": platform.processor(),
                "architecture": platform.architecture()[0],
                "cpu_count": psutil.cpu_count(),
                "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
                "disk_usage": {
                    "total_gb": round(psutil.disk_usage('C:').total / (1024**3), 2),
                    "used_gb": round(psutil.disk_usage('C:').used / (1024**3), 2),
                    "free_gb": round(psutil.disk_usage('C:').free / (1024**3), 2)
                }
            }
        except Exception as e:
            logger.error(f"Failed to get system info: {e}")
            return {}