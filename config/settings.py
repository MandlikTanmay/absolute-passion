import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
CONFIG_DIR = BASE_DIR / "config"
LOGS_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"
PLUGINS_DIR = BASE_DIR / "plugins"

# Ensure directories exist
for directory in [LOGS_DIR, DATA_DIR, PLUGINS_DIR]:
    directory.mkdir(exist_ok=True)

# LLM Configuration - Multiple Providers
# Primary: Google Gemini AI
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "your-google-api-key-here")
GOOGLE_MODEL = "gemini-2.5-flash-lite"  # Latest Google model

# Alternative: Grok (xAI)
GROK_API_KEY = os.getenv("GROK_API_KEY", "your-grok-api-key-here")
GROK_MODEL = "grok-beta"

# Alternative: Hugging Face
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "your-huggingface-api-key-here")
HUGGINGFACE_MODEL = "meta-llama/Llama-2-7b-chat-hf"

# Primary LLM provider (google, grok, huggingface)
PRIMARY_LLM_PROVIDER = "google"

# LLM Configuration
LLM_TEMPERATURE = 0.1
LLM_MAX_TOKENS = 500

# Speech Configuration
SPEECH_TIMEOUT = 5
SPEECH_PHRASE_TIMEOUT = 1
WAKE_WORD = "assistant"
CONTINUOUS_LISTENING = False

# TTS Configuration
TTS_RATE = 200
TTS_VOLUME = 0.9

# App Configuration
APP_ALIASES_FILE = CONFIG_DIR / "app_aliases.json"
AUTOMATION_RULES_FILE = DATA_DIR / "automation_rules.json"
SCHEDULED_TASKS_FILE = DATA_DIR / "scheduled_tasks.json"

# Logging Configuration
LOG_FILE = LOGS_DIR / "assistant.log"
ACTION_LOG_FILE = LOGS_DIR / "actions.log"
LOG_LEVEL = "INFO"
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# Safety Configuration
DANGEROUS_ACTIONS = ["shutdown", "restart", "delete", "format"]
CONFIRMATION_TIMEOUT = 10  # seconds
MAX_RETRY_ATTEMPTS = 3
DRY_RUN_MODE = False

# File Operation Limits
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
ALLOWED_FILE_EXTENSIONS = [
    ".txt", ".py", ".js", ".html", ".css", ".json", ".xml", ".csv",
    ".md", ".yml", ".yaml", ".ini", ".cfg", ".log"
]
FORBIDDEN_PATHS = [
    "C:\\Windows\\System32",
    "C:\\Program Files",
    "C:\\Program Files (x86)"
]

# Browser Configuration
DEFAULT_BROWSER = "chrome"
BROWSER_TIMEOUT = 30

# Email Configuration
EMAIL_CLIENT = "outlook"  # outlook, gmail, thunderbird
EMAIL_TIMEOUT = 30
EMAIL_MAX_ATTACHMENTS = 10
EMAIL_MAX_ATTACHMENT_SIZE = 25 * 1024 * 1024  # 25MB

# System Monitoring
MONITOR_INTERVAL = 60  # seconds
CPU_THRESHOLD = 80  # percent
MEMORY_THRESHOLD = 85  # percent
DISK_THRESHOLD = 90  # percent
BATTERY_THRESHOLD = 20  # percent
TEMPERATURE_THRESHOLD = 80  # celsius

# Developer Tools
DEFAULT_CODE_EDITOR = "vscode"
DEFAULT_TERMINAL = "cmd"
GIT_TIMEOUT = 300  # 5 minutes
SUPPORTED_LANGUAGES = [
    "python", "javascript", "typescript", "java", "c#", "cpp", "go", "rust"
]

# Automation
MAX_AUTOMATION_RULES = 50
RULE_EXECUTION_TIMEOUT = 60  # seconds
MAX_SCHEDULED_TASKS = 100
TASK_RETRY_ATTEMPTS = 3

# Communication
SUPPORTED_PLATFORMS = ["slack", "teams", "discord", "telegram"]
MESSAGE_MAX_LENGTH = 2000
COMMUNICATION_TIMEOUT = 30

# Calendar & Tasks
CALENDAR_PROVIDER = "outlook"  # outlook, google, apple
DEFAULT_REMINDER_MINUTES = 15
MAX_EVENTS_PER_DAY = 50
TODO_MAX_TASKS = 1000

# Voice & Speech
SUPPORTED_VOICE_LANGUAGES = ["en-US", "en-GB", "es-ES", "fr-FR", "de-DE"]
VOICE_CONFIDENCE_THRESHOLD = 0.7
WAKE_WORD_SENSITIVITY = 0.5
VOICE_FEEDBACK = True

# Window Control
WINDOW_ANIMATION_DELAY = 0.2  # seconds
MAX_WINDOWS_PER_APP = 10
WINDOW_DETECTION_TIMEOUT = 5

# File Operations
FILE_BACKUP_ENABLED = True
BACKUP_RETENTION_DAYS = 30
COMPRESSION_LEVEL = 6  # 1-9
FILE_SEARCH_MAX_RESULTS = 1000

# Security
WHITELISTED_DOMAINS = [
    "github.com", "stackoverflow.com", "google.com", "microsoft.com",
    "openai.com", "python.org", "nodejs.org", "npmjs.com"
]
BLACKLISTED_COMMANDS = [
    "format", "del /f /s /q", "rm -rf", "shutdown /f",
    "diskpart", "fdisk", "mkfs", "dd if="
]
PERMISSION_LEVELS = ["basic", "advanced", "admin"]
DEFAULT_PERMISSION_LEVEL = "basic"
SESSION_TIMEOUT = 3600  # 1 hour

# Plugin System
PLUGIN_TIMEOUT = 30
MAX_PLUGINS = 20
PLUGIN_SANDBOX = True

# Performance
MAX_CONCURRENT_TASKS = 5
TASK_QUEUE_SIZE = 100
MEMORY_LIMIT_MB = 512
CPU_LIMIT_PERCENT = 25

# Logging Setup
def setup_logging():
    """Setup logging configuration"""
    import logging
    from logging.handlers import RotatingFileHandler
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Setup file handler
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=MAX_LOG_SIZE, backupCount=LOG_BACKUP_COUNT
    )
    file_handler.setFormatter(formatter)
    
    # Setup console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        handlers=[file_handler, console_handler]
    )