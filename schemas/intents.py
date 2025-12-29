from pydantic import BaseModel, Field
from typing import Optional, Literal, List, Dict, Any
from enum import Enum
from datetime import datetime

class IntentType(str, Enum):
    # Existing intents
    APP_LAUNCH = "app_launch"
    APP_CLOSE = "app_close"
    SYSTEM_CONTROL = "system_control"
    CODE_GENERATION = "code_generation"
    UNKNOWN = "unknown"
    
    # New intents
    WINDOW_CONTROL = "window_control"
    FILE_OPERATION = "file_operation"
    BROWSER_CONTROL = "browser_control"
    EMAIL_OPERATION = "email_operation"
    SCHEDULE_TASK = "schedule_task"
    AUTOMATION_RULE = "automation_rule"
    SYSTEM_MONITOR = "system_monitor"
    SEARCH_OPERATION = "search_operation"
    DEVELOPER_TOOLS = "developer_tools"
    COMMUNICATION = "communication"
    VOICE_CONTROL = "voice_control"
    SECURITY_CONTROL = "security_control"
    CALENDAR_OPERATION = "calendar_operation"
    TODO_MANAGEMENT = "todo_management"

class SystemAction(str, Enum):
    SHUTDOWN = "shutdown"
    RESTART = "restart"
    SLEEP = "sleep"
    HIBERNATE = "hibernate"
    LOCK = "lock"
    LOGOUT = "logout"
    SCHEDULE_SHUTDOWN = "schedule_shutdown"
    CANCEL_SHUTDOWN = "cancel_shutdown"

class WindowAction(str, Enum):
    MINIMIZE = "minimize"
    MAXIMIZE = "maximize"
    RESTORE = "restore"
    SWITCH_TO = "switch_to"
    CLOSE = "close"
    MOVE = "move"
    RESIZE = "resize"

class FileOperation(str, Enum):
    CREATE = "create"
    DELETE = "delete"
    MOVE = "move"
    COPY = "copy"
    RENAME = "rename"
    COMPRESS = "compress"
    EXTRACT = "extract"
    READ = "read"
    SUMMARIZE = "summarize"
    ORGANIZE = "organize"

class BrowserAction(str, Enum):
    OPEN_URL = "open_url"
    SEARCH = "search"
    NEW_TAB = "new_tab"
    CLOSE_TAB = "close_tab"
    DOWNLOAD = "download"
    SUMMARIZE_PAGE = "summarize_page"

class EmailAction(str, Enum):
    SEND = "send"
    READ = "read"
    REPLY = "reply"
    FORWARD = "forward"
    DELETE = "delete"
    SEARCH = "search"

class DeveloperAction(str, Enum):
    CREATE_PROJECT = "create_project"
    RUN_CODE = "run_code"
    GIT_CLONE = "git_clone"
    GIT_COMMIT = "git_commit"
    GIT_PUSH = "git_push"
    GIT_PULL = "git_pull"
    TERMINAL_COMMAND = "terminal_command"

class VoiceAction(str, Enum):
    ENABLE_WAKE_WORD = "enable_wake_word"
    DISABLE_WAKE_WORD = "disable_wake_word"
    SET_LANGUAGE = "set_language"
    CONTINUOUS_LISTENING = "continuous_listening"
    VOICE_CONFIRMATION = "voice_confirmation"

class SecurityAction(str, Enum):
    UNDO_LAST = "undo_last"
    ENABLE_DRY_RUN = "enable_dry_run"
    DISABLE_DRY_RUN = "disable_dry_run"
    CHECK_PERMISSIONS = "check_permissions"
    WHITELIST_COMMAND = "whitelist_command"

class CalendarAction(str, Enum):
    CREATE_EVENT = "create_event"
    DELETE_EVENT = "delete_event"
    UPDATE_EVENT = "update_event"
    LIST_EVENTS = "list_events"
    SET_REMINDER = "set_reminder"

class TodoAction(str, Enum):
    ADD_TASK = "add_task"
    COMPLETE_TASK = "complete_task"
    DELETE_TASK = "delete_task"
    LIST_TASKS = "list_tasks"
    SET_PRIORITY = "set_priority"


class BaseIntent(BaseModel):
    intent: IntentType
    requires_confirmation: bool = False
    dry_run: bool = False

# Existing intents (preserved for backward compatibility)
class AppLaunchIntent(BaseIntent):
    intent: Literal[IntentType.APP_LAUNCH] = IntentType.APP_LAUNCH
    application: str = Field(..., min_length=1)
    arguments: Optional[List[str]] = None

class AppCloseIntent(BaseIntent):
    intent: Literal[IntentType.APP_CLOSE] = IntentType.APP_CLOSE
    application: str = Field(..., min_length=1)
    force: bool = False

class SystemControlIntent(BaseIntent):
    intent: Literal[IntentType.SYSTEM_CONTROL] = IntentType.SYSTEM_CONTROL
    action: SystemAction
    requires_confirmation: bool = True
    delay_minutes: Optional[int] = None

class CodeGenerationIntent(BaseIntent):
    intent: Literal[IntentType.CODE_GENERATION] = IntentType.CODE_GENERATION
    application: str = Field(default="vscode")
    language: str = Field(..., min_length=1)
    filename: str = Field(..., min_length=1)
    code: str = Field(..., min_length=1)
    project_path: Optional[str] = None

# New intent classes
class WindowControlIntent(BaseIntent):
    intent: Literal[IntentType.WINDOW_CONTROL] = IntentType.WINDOW_CONTROL
    action: WindowAction
    application: str = Field(..., min_length=1)
    coordinates: Optional[Dict[str, int]] = None
    size: Optional[Dict[str, int]] = None

class FileOperationIntent(BaseIntent):
    intent: Literal[IntentType.FILE_OPERATION] = IntentType.FILE_OPERATION
    operation: FileOperation
    source_path: str = Field(..., min_length=1)
    destination_path: Optional[str] = None
    pattern: Optional[str] = None
    requires_confirmation: bool = True  # File operations are destructive

class BrowserControlIntent(BaseIntent):
    intent: Literal[IntentType.BROWSER_CONTROL] = IntentType.BROWSER_CONTROL
    action: BrowserAction
    url: Optional[str] = None
    query: Optional[str] = None
    browser: str = Field(default="chrome")

class EmailOperationIntent(BaseIntent):
    intent: Literal[IntentType.EMAIL_OPERATION] = IntentType.EMAIL_OPERATION
    action: EmailAction
    to: Optional[List[str]] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    search_query: Optional[str] = None

class ScheduleTaskIntent(BaseIntent):
    intent: Literal[IntentType.SCHEDULE_TASK] = IntentType.SCHEDULE_TASK
    task_type: str = Field(..., min_length=1)
    schedule_time: datetime
    description: str = Field(..., min_length=1)
    recurring: bool = False
    reminder_minutes: Optional[int] = None

class AutomationRuleIntent(BaseIntent):
    intent: Literal[IntentType.AUTOMATION_RULE] = IntentType.AUTOMATION_RULE
    rule_name: str = Field(..., min_length=1)
    trigger: Dict[str, Any]
    actions: List[Dict[str, Any]]
    enabled: bool = True

class SystemMonitorIntent(BaseIntent):
    intent: Literal[IntentType.SYSTEM_MONITOR] = IntentType.SYSTEM_MONITOR
    metric: str = Field(..., min_length=1)  # cpu, memory, disk, battery
    threshold: Optional[float] = None
    alert: bool = False

class SearchOperationIntent(BaseIntent):
    intent: Literal[IntentType.SEARCH_OPERATION] = IntentType.SEARCH_OPERATION
    query: str = Field(..., min_length=1)
    search_type: str = Field(default="file")  # file, web, email
    location: Optional[str] = None

class DeveloperToolsIntent(BaseIntent):
    intent: Literal[IntentType.DEVELOPER_TOOLS] = IntentType.DEVELOPER_TOOLS
    action: DeveloperAction
    project_name: Optional[str] = None
    repository_url: Optional[str] = None
    command: Optional[str] = None
    language: Optional[str] = None

class CommunicationIntent(BaseIntent):
    intent: Literal[IntentType.COMMUNICATION] = IntentType.COMMUNICATION
    platform: str = Field(..., min_length=1)  # slack, teams, discord
    action: str = Field(..., min_length=1)  # send, read, status
    message: Optional[str] = None
    recipient: Optional[str] = None

class VoiceControlIntent(BaseIntent):
    intent: Literal[IntentType.VOICE_CONTROL] = IntentType.VOICE_CONTROL
    action: VoiceAction
    language: Optional[str] = None
    wake_word: Optional[str] = None
    enabled: bool = True

class SecurityControlIntent(BaseIntent):
    intent: Literal[IntentType.SECURITY_CONTROL] = IntentType.SECURITY_CONTROL
    action: SecurityAction
    command: Optional[str] = None
    requires_confirmation: bool = True

class CalendarOperationIntent(BaseIntent):
    intent: Literal[IntentType.CALENDAR_OPERATION] = IntentType.CALENDAR_OPERATION
    action: CalendarAction
    title: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    description: Optional[str] = None
    reminder_minutes: Optional[int] = None

class TodoManagementIntent(BaseIntent):
    intent: Literal[IntentType.TODO_MANAGEMENT] = IntentType.TODO_MANAGEMENT
    action: TodoAction
    task_id: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = Field(default="medium")  # low, medium, high
    due_date: Optional[datetime] = None

class UnknownIntent(BaseIntent):
    intent: Literal[IntentType.UNKNOWN] = IntentType.UNKNOWN
    message: str = "Command not recognized"