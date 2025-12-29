import logging
from typing import Dict, Any, Tuple, List
from pathlib import Path
from schemas.intents import (
    SystemAction, FileOperation, BrowserAction, 
    EmailAction, DeveloperAction, IntentType
)
from config.settings import (
    DANGEROUS_ACTIONS, FORBIDDEN_PATHS, ALLOWED_FILE_EXTENSIONS,
    WHITELISTED_DOMAINS, BLACKLISTED_COMMANDS, MAX_FILE_SIZE
)

logger = logging.getLogger(__name__)

class PermissionManager:
    """Enhanced permission manager for all intent types"""
    
    def __init__(self):
        self.permission_handler = PermissionHandler()
    
    def check_permission(self, intent_data: Dict[str, Any]) -> bool:
        """Check if user has permission to execute intent"""
        try:
            valid, message = self.permission_handler.validate_intent(intent_data)
            if not valid:
                logger.warning(f"Permission denied: {message}")
            return valid
        except Exception as e:
            logger.error(f"Permission check error: {e}")
            return False

class PermissionHandler:
    def __init__(self):
        self.dangerous_actions = set(DANGEROUS_ACTIONS)
        self.forbidden_paths = [Path(p) for p in FORBIDDEN_PATHS]
        self.allowed_extensions = set(ALLOWED_FILE_EXTENSIONS)
        self.whitelisted_domains = set(WHITELISTED_DOMAINS)
        self.blacklisted_commands = set(BLACKLISTED_COMMANDS)
    
    def validate_intent(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate intent for safety and permissions"""
        intent_type = intent_data.get("intent")
        
        # Route to specific validators
        validators = {
            "system_control": self._validate_system_control,
            "app_launch": self._validate_app_launch,
            "app_close": self._validate_app_close,
            "code_generation": self._validate_code_generation,
            "window_control": self._validate_window_control,
            "file_operation": self._validate_file_operation,
            "browser_control": self._validate_browser_control,
            "email_operation": self._validate_email_operation,
            "developer_tools": self._validate_developer_tools,
            "calendar_operation": self._validate_calendar_operation,
            "todo_management": self._validate_todo_management,
            "schedule_task": self._validate_schedule_task,
            "automation_rule": self._validate_automation_rule,
            "system_monitor": self._validate_system_monitor,
            "search_operation": self._validate_search_operation,
            "communication": self._validate_communication,
            "voice_control": self._validate_voice_control,
            "security_control": self._validate_security_control,
            "unknown": lambda x: (True, "Unknown command - safe to process")
        }
        
        validator = validators.get(intent_type)
        if not validator:
            return False, f"Unrecognized intent type: {intent_type}"
        
        return validator(intent_data)
    
    
    def _validate_system_control(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate system control actions"""
        action = intent_data.get("action")
        
        if not action:
            return False, "System control action not specified"
        
        if action not in [e.value for e in SystemAction]:
            return False, f"Invalid system action: {action}"
        
        # All system actions are considered dangerous
        if not intent_data.get("requires_confirmation", False):
            logger.warning(f"System action {action} should require confirmation")
            intent_data["requires_confirmation"] = True
        
        return True, f"System action {action} validated - requires confirmation"
    
    def _validate_app_launch(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate app launch requests"""
        app_name = intent_data.get("application")
        
        if not app_name:
            return False, "Application name not specified"
        
        if len(app_name.strip()) == 0:
            return False, "Application name is empty"
        
        # Enhanced safety checks
        dangerous_apps = ["format", "del", "rm", "rmdir", "taskkill", "reg", "regedit"]
        if any(dangerous in app_name.lower() for dangerous in dangerous_apps):
            return False, f"Dangerous application blocked: {app_name}"
        
        # Check arguments for dangerous patterns
        arguments = intent_data.get("arguments", [])
        for arg in arguments:
            if any(cmd in arg.lower() for cmd in self.blacklisted_commands):
                return False, f"Dangerous argument detected: {arg}"
        
        return True, f"App launch for {app_name} validated"
    
    def _validate_app_close(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate app close requests"""
        app_name = intent_data.get("application")
        
        if not app_name:
            return False, "Application name not specified"
        
        if len(app_name.strip()) == 0:
            return False, "Application name is empty"
        
        # Prevent closing critical system processes
        critical_processes = ["explorer", "winlogon", "csrss", "smss"]
        if any(critical in app_name.lower() for critical in critical_processes):
            return False, f"Cannot close critical system process: {app_name}"
        
        return True, f"App close for {app_name} validated"
    
    def _validate_code_generation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate code generation requests"""
        required_fields = ["language", "filename", "code"]
        
        for field in required_fields:
            if not intent_data.get(field):
                return False, f"Code generation missing required field: {field}"
        
        # Enhanced safety checks for code content
        code = intent_data.get("code", "")
        dangerous_patterns = [
            "os.system", "subprocess.call", "exec(", "eval(", "__import__",
            "open(", "file(", "input(", "raw_input(", "compile("
        ]
        
        for pattern in dangerous_patterns:
            if pattern in code:
                return False, f"Dangerous code pattern detected: {pattern}"
        
        # Validate filename and extension
        filename = intent_data.get("filename", "")
        file_ext = Path(filename).suffix.lower()
        if file_ext not in self.allowed_extensions:
            return False, f"Unsupported file extension: {file_ext}"
        
        # Validate project path if provided
        project_path = intent_data.get("project_path")
        if project_path and not self._is_safe_path(Path(project_path)):
            return False, f"Unsafe project path: {project_path}"
        
        return True, "Code generation validated"
    
    def _validate_window_control(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate window control operations"""
        action = intent_data.get("action")
        application = intent_data.get("application")
        
        if not action or not application:
            return False, "Window control requires action and application"
        
        # Prevent manipulation of critical system windows
        critical_apps = ["winlogon", "csrss", "smss", "services"]
        if any(critical in application.lower() for critical in critical_apps):
            return False, f"Cannot control critical system window: {application}"
        
        return True, f"Window control {action} for {application} validated"
    
    def _validate_file_operation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate file operations"""
        operation = intent_data.get("operation")
        source_path = intent_data.get("source_path")
        
        if not operation or not source_path:
            return False, "File operation requires operation type and source path"
        
        source = Path(source_path)
        
        # Check if path is safe
        if not self._is_safe_path(source):
            return False, f"Unsafe file path: {source_path}"
        
        # Destructive operations require confirmation
        destructive_ops = [FileOperation.DELETE, FileOperation.MOVE]
        if operation in [op.value for op in destructive_ops]:
            intent_data["requires_confirmation"] = True
        
        # Check file size limits for read operations
        if operation == FileOperation.READ.value and source.exists():
            if source.stat().st_size > MAX_FILE_SIZE:
                return False, f"File too large: {source.stat().st_size} bytes"
        
        # Validate destination path if provided
        dest_path = intent_data.get("destination_path")
        if dest_path and not self._is_safe_path(Path(dest_path)):
            return False, f"Unsafe destination path: {dest_path}"
        
        return True, f"File operation {operation} validated"
    
    def _validate_browser_control(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate browser control operations"""
        action = intent_data.get("action")
        url = intent_data.get("url")
        
        if not action:
            return False, "Browser action not specified"
        
        # Validate URLs for safety
        if url and action == BrowserAction.OPEN_URL.value:
            if not self._is_safe_url(url):
                return False, f"Unsafe URL blocked: {url}"
        
        return True, f"Browser action {action} validated"
    
    def _validate_email_operation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate email operations"""
        action = intent_data.get("action")
        
        if not action:
            return False, "Email action not specified"
        
        # Validate email addresses if provided
        recipients = intent_data.get("to", [])
        for email in recipients:
            if not self._is_valid_email(email):
                return False, f"Invalid email address: {email}"
        
        return True, f"Email action {action} validated"
    
    def _validate_developer_tools(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate developer tool operations"""
        action = intent_data.get("action")
        
        if not action:
            return False, "Developer action not specified"
        
        # Validate repository URLs
        repo_url = intent_data.get("repository_url")
        if repo_url and not self._is_safe_url(repo_url):
            return False, f"Unsafe repository URL: {repo_url}"
        
        # Validate terminal commands
        command = intent_data.get("command")
        if command:
            if any(dangerous in command.lower() for dangerous in self.blacklisted_commands):
                return False, f"Dangerous command blocked: {command}"
        
        return True, f"Developer action {action} validated"
    
    def _validate_calendar_operation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate calendar operations"""
        action = intent_data.get("action")
        if not action:
            return False, "Calendar action not specified"
        return True, f"Calendar action {action} validated"
    
    def _validate_todo_management(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate todo management operations"""
        action = intent_data.get("action")
        if not action:
            return False, "Todo action not specified"
        return True, f"Todo action {action} validated"
    
    def _validate_schedule_task(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate scheduled task operations"""
        task_type = intent_data.get("task_type")
        if not task_type:
            return False, "Task type not specified"
        return True, f"Schedule task {task_type} validated"
    
    def _validate_automation_rule(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate automation rule operations"""
        rule_name = intent_data.get("rule_name")
        if not rule_name:
            return False, "Rule name not specified"
        return True, f"Automation rule {rule_name} validated"
    
    def _validate_system_monitor(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate system monitoring operations"""
        action = intent_data.get("action", intent_data.get("metric", ""))
        if not action:
            return False, "Monitor action/metric not specified"
        return True, f"System monitor {action} validated"
    
    def _validate_search_operation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate search operations"""
        query = intent_data.get("query")
        if not query:
            return False, "Search query not specified"
        return True, f"Search operation validated"
    
    def _validate_communication(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate communication operations"""
        platform = intent_data.get("platform")
        action = intent_data.get("action")
        if not platform or not action:
            return False, "Communication platform and action required"
        return True, f"Communication {action} on {platform} validated"
    
    def _validate_voice_control(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate voice control operations"""
        action = intent_data.get("action")
        if not action:
            return False, "Voice action not specified"
        return True, f"Voice control {action} validated"
    
    def _validate_security_control(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate security control operations"""
        action = intent_data.get("action")
        if not action:
            return False, "Security action not specified"
        
        # Security actions require confirmation
        intent_data["requires_confirmation"] = True
        return True, f"Security action {action} validated - requires confirmation"
    
    def _is_safe_path(self, path: Path) -> bool:
        """Check if file path is safe to access"""
        try:
            resolved_path = path.resolve()
            
            # Check against forbidden paths
            for forbidden in self.forbidden_paths:
                if resolved_path.is_relative_to(forbidden):
                    return False
            
            return True
        except (OSError, ValueError):
            return False
    
    def _is_safe_url(self, url: str) -> bool:
        """Check if URL is safe to access"""
        url_lower = url.lower()
        
        # Block dangerous protocols
        dangerous_protocols = ["file://", "ftp://", "javascript:", "data:"]
        if any(protocol in url_lower for protocol in dangerous_protocols):
            return False
        
        # Check against whitelist if URL is not localhost
        if not any(domain in url_lower for domain in ["localhost", "127.0.0.1"]):
            if not any(domain in url_lower for domain in self.whitelisted_domains):
                logger.warning(f"URL not in whitelist: {url}")
        
        return True
    
    def _is_valid_email(self, email: str) -> bool:
        """Basic email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def requires_confirmation(self, intent_data: Dict[str, Any]) -> bool:
        """Check if intent requires user confirmation"""
        return intent_data.get("requires_confirmation", False)