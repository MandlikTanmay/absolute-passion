import logging
import webbrowser
import subprocess
from typing import Dict, Any, Tuple
from .base_executor import BaseExecutor
from config.settings import SUPPORTED_PLATFORMS, MESSAGE_MAX_LENGTH, COMMUNICATION_TIMEOUT

logger = logging.getLogger(__name__)

class CommunicationExecutor(BaseExecutor):
    """Executor for communication platform operations"""
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute communication intent"""
        platform = intent_data.get("platform", "").lower()
        action = intent_data.get("action", "").lower()
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute {action} on {platform}"
        
        if platform not in SUPPORTED_PLATFORMS:
            return False, f"Unsupported platform: {platform}"
        
        try:
            if action == "send":
                return self._send_message(intent_data)
            elif action == "read":
                return self._read_messages(intent_data)
            elif action == "status":
                return self._set_status(intent_data)
            elif action == "open":
                return self._open_platform(intent_data)
            else:
                return False, f"Unsupported action: {action}"
        
        except Exception as e:
            logger.error(f"Communication executor error: {e}")
            return False, f"Communication operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Communication {action} on {platform}")
    
    def _send_message(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Send a message on the specified platform"""
        platform = intent_data.get("platform", "").lower()
        message = intent_data.get("message", "")
        recipient = intent_data.get("recipient", "")
        
        if not message:
            return False, "Message content is required"
        
        if len(message) > MESSAGE_MAX_LENGTH:
            return False, f"Message too long (max {MESSAGE_MAX_LENGTH} characters)"
        
        try:
            if platform == "slack":
                return self._send_slack_message(message, recipient)
            elif platform == "teams":
                return self._send_teams_message(message, recipient)
            elif platform == "discord":
                return self._send_discord_message(message, recipient)
            elif platform == "telegram":
                return self._send_telegram_message(message, recipient)
            else:
                return False, f"Sending messages not implemented for {platform}"
        
        except Exception as e:
            return False, f"Failed to send message: {str(e)}"
    
    def _send_slack_message(self, message: str, recipient: str) -> Tuple[bool, str]:
        """Send message via Slack (opens Slack app/web)"""
        try:
            # Try to open Slack desktop app first
            try:
                subprocess.run(["slack.exe"], check=True, timeout=5)
                return True, f"Slack opened - please send message manually: {message[:50]}..."
            except (subprocess.SubprocessError, FileNotFoundError):
                # Fallback to web version
                webbrowser.open("https://slack.com/signin")
                return True, f"Slack web opened - please send message manually: {message[:50]}..."
        
        except Exception as e:
            return False, f"Failed to open Slack: {str(e)}"
    
    def _send_teams_message(self, message: str, recipient: str) -> Tuple[bool, str]:
        """Send message via Microsoft Teams"""
        try:
            # Try to open Teams desktop app
            try:
                subprocess.run(["ms-teams:"], shell=True, check=True, timeout=5)
                return True, f"Teams opened - please send message manually: {message[:50]}..."
            except subprocess.SubprocessError:
                # Fallback to web version
                webbrowser.open("https://teams.microsoft.com")
                return True, f"Teams web opened - please send message manually: {message[:50]}..."
        
        except Exception as e:
            return False, f"Failed to open Teams: {str(e)}"
    
    def _send_discord_message(self, message: str, recipient: str) -> Tuple[bool, str]:
        """Send message via Discord"""
        try:
            # Try to open Discord desktop app
            try:
                subprocess.run(["discord.exe"], check=True, timeout=5)
                return True, f"Discord opened - please send message manually: {message[:50]}..."
            except (subprocess.SubprocessError, FileNotFoundError):
                # Fallback to web version
                webbrowser.open("https://discord.com/app")
                return True, f"Discord web opened - please send message manually: {message[:50]}..."
        
        except Exception as e:
            return False, f"Failed to open Discord: {str(e)}"
    
    def _send_telegram_message(self, message: str, recipient: str) -> Tuple[bool, str]:
        """Send message via Telegram"""
        try:
            # Try to open Telegram desktop app
            try:
                subprocess.run(["telegram.exe"], check=True, timeout=5)
                return True, f"Telegram opened - please send message manually: {message[:50]}..."
            except (subprocess.SubprocessError, FileNotFoundError):
                # Fallback to web version
                webbrowser.open("https://web.telegram.org")
                return True, f"Telegram web opened - please send message manually: {message[:50]}..."
        
        except Exception as e:
            return False, f"Failed to open Telegram: {str(e)}"
    
    def _read_messages(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Read messages from the specified platform"""
        platform = intent_data.get("platform", "").lower()
        
        try:
            return self._open_platform(intent_data)
        
        except Exception as e:
            return False, f"Failed to read messages: {str(e)}"
    
    def _set_status(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Set status on the specified platform"""
        platform = intent_data.get("platform", "").lower()
        status = intent_data.get("message", "")
        
        try:
            success, message = self._open_platform(intent_data)
            if success:
                return True, f"{message} - please set status manually: {status}"
            else:
                return False, message
        
        except Exception as e:
            return False, f"Failed to set status: {str(e)}"
    
    def _open_platform(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Open the specified communication platform"""
        platform = intent_data.get("platform", "").lower()
        
        platform_urls = {
            "slack": "https://slack.com/signin",
            "teams": "https://teams.microsoft.com",
            "discord": "https://discord.com/app",
            "telegram": "https://web.telegram.org"
        }
        
        platform_apps = {
            "slack": "slack.exe",
            "teams": "ms-teams:",
            "discord": "discord.exe",
            "telegram": "telegram.exe"
        }
        
        try:
            # Try desktop app first
            if platform in platform_apps:
                try:
                    if platform == "teams":
                        subprocess.run([platform_apps[platform]], shell=True, check=True, timeout=5)
                    else:
                        subprocess.run([platform_apps[platform]], check=True, timeout=5)
                    return True, f"{platform.title()} desktop app opened"
                except (subprocess.SubprocessError, FileNotFoundError):
                    pass
            
            # Fallback to web version
            if platform in platform_urls:
                webbrowser.open(platform_urls[platform])
                return True, f"{platform.title()} web app opened"
            else:
                return False, f"Unknown platform: {platform}"
        
        except Exception as e:
            return False, f"Failed to open {platform}: {str(e)}"