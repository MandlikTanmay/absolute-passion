import webbrowser
import logging
from typing import Dict, Any, Tuple
from urllib.parse import quote_plus
from .base_executor import BaseExecutor
from config.settings import DEFAULT_BROWSER

logger = logging.getLogger(__name__)

class BrowserExecutor(BaseExecutor):
    """Executor for browser automation"""
    
    def __init__(self):
        super().__init__()
        self.browser_map = {
            "chrome": "chrome",
            "firefox": "firefox",
            "edge": "edge",
            "default": None
        }
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute browser control intent"""
        action = intent_data.get("action")
        
        try:
            if action == "open_url":
                return self._open_url(intent_data)
            elif action == "search":
                return self._search(intent_data)
            elif action == "new_tab":
                return self._new_tab(intent_data)
            else:
                return False, f"Unsupported browser action: {action}"
        
        except Exception as e:
            logger.error(f"Browser executor error: {e}")
            return False, f"Browser operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Browser action {action} completed")
    
    def _open_url(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Open a URL in browser"""
        url = intent_data.get("url")
        browser = intent_data.get("browser", DEFAULT_BROWSER)
        
        if not url:
            return False, "URL required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would open {url}"
        
        try:
            # Ensure URL has protocol
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Get browser controller
            browser_name = self.browser_map.get(browser.lower())
            
            if browser_name:
                controller = webbrowser.get(browser_name)
                controller.open(url, new=2)  # new=2 opens in new tab
            else:
                webbrowser.open(url, new=2)
            
            return True, f"Opened {url}"
        
        except Exception as e:
            return False, f"Failed to open URL: {str(e)}"
    
    def _search(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Search on Google or YouTube"""
        query = intent_data.get("query")
        search_engine = intent_data.get("search_engine", "google")
        
        if not query:
            return False, "Search query required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would search for '{query}'"
        
        try:
            encoded_query = quote_plus(query)
            
            if search_engine.lower() == "youtube":
                url = f"https://www.youtube.com/results?search_query={encoded_query}"
            else:
                url = f"https://www.google.com/search?q={encoded_query}"
            
            webbrowser.open(url, new=2)
            return True, f"Searched for '{query}' on {search_engine}"
        
        except Exception as e:
            return False, f"Search failed: {str(e)}"
    
    def _new_tab(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Open a new browser tab"""
        url = intent_data.get("url", "about:blank")
        
        if self.dry_run_check(intent_data):
            return True, "DRY RUN: Would open new tab"
        
        try:
            webbrowser.open(url, new=2)
            return True, "Opened new tab"
        
        except Exception as e:
            return False, f"Failed to open tab: {str(e)}"
