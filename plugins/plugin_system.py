"""
Plugin System for AI Assistant
Allows loading and executing custom plugins
"""

import os
import sys
import importlib.util
import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from abc import ABC, abstractmethod
from config.settings import PLUGINS_DIR, PLUGIN_TIMEOUT, MAX_PLUGINS, PLUGIN_SANDBOX

logger = logging.getLogger(__name__)

class BasePlugin(ABC):
    """Base class for all plugins"""
    
    def __init__(self):
        self.name = self.__class__.__name__
        self.version = "1.0.0"
        self.description = "Base plugin"
        self.enabled = True
    
    @abstractmethod
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute plugin functionality"""
        pass
    
    @abstractmethod
    def get_supported_intents(self) -> List[str]:
        """Return list of intent types this plugin supports"""
        pass
    
    def initialize(self) -> bool:
        """Initialize plugin (called when loaded)"""
        return True
    
    def cleanup(self) -> bool:
        """Cleanup plugin resources (called when unloaded)"""
        return True
    
    def get_info(self) -> Dict[str, Any]:
        """Get plugin information"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "enabled": self.enabled,
            "supported_intents": self.get_supported_intents()
        }

class PluginManager:
    """Manages loading and execution of plugins"""
    
    def __init__(self):
        self.plugins: Dict[str, BasePlugin] = {}
        self.plugin_intents: Dict[str, List[str]] = {}  # intent -> plugin names
        self.loaded_count = 0
    
    def load_plugins(self) -> Tuple[int, List[str]]:
        """Load all plugins from plugins directory"""
        loaded = 0
        errors = []
        
        if not PLUGINS_DIR.exists():
            PLUGINS_DIR.mkdir(exist_ok=True)
            return 0, []
        
        for plugin_file in PLUGINS_DIR.glob("*.py"):
            if plugin_file.name.startswith("__"):
                continue
            
            try:
                if self.loaded_count >= MAX_PLUGINS:
                    errors.append(f"Maximum plugins ({MAX_PLUGINS}) reached")
                    break
                
                success, error = self._load_plugin(plugin_file)
                if success:
                    loaded += 1
                    self.loaded_count += 1
                else:
                    errors.append(error)
            
            except Exception as e:
                errors.append(f"Error loading {plugin_file.name}: {str(e)}")
        
        logger.info(f"Loaded {loaded} plugins, {len(errors)} errors")
        return loaded, errors
    
    def _load_plugin(self, plugin_file: Path) -> Tuple[bool, Optional[str]]:
        """Load a single plugin file"""
        try:
            # Load module
            spec = importlib.util.spec_from_file_location(
                plugin_file.stem, plugin_file
            )
            if not spec or not spec.loader:
                return False, f"Could not load spec for {plugin_file.name}"
            
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find plugin class
            plugin_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, BasePlugin) and 
                    attr != BasePlugin):
                    plugin_class = attr
                    break
            
            if not plugin_class:
                return False, f"No plugin class found in {plugin_file.name}"
            
            # Instantiate plugin
            plugin = plugin_class()
            
            # Initialize plugin
            if not plugin.initialize():
                return False, f"Plugin {plugin.name} failed to initialize"
            
            # Register plugin
            self.plugins[plugin.name] = plugin
            
            # Register supported intents
            for intent in plugin.get_supported_intents():
                if intent not in self.plugin_intents:
                    self.plugin_intents[intent] = []
                self.plugin_intents[intent].append(plugin.name)
            
            logger.info(f"Loaded plugin: {plugin.name} v{plugin.version}")
            return True, None
        
        except Exception as e:
            return False, f"Failed to load {plugin_file.name}: {str(e)}"
    
    def execute_plugin(self, intent_type: str, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute plugins that support the given intent"""
        if intent_type not in self.plugin_intents:
            return False, f"No plugins support intent: {intent_type}"
        
        plugin_names = self.plugin_intents[intent_type]
        
        for plugin_name in plugin_names:
            if plugin_name not in self.plugins:
                continue
            
            plugin = self.plugins[plugin_name]
            if not plugin.enabled:
                continue
            
            try:
                success, message = plugin.execute(intent_data)
                if success:
                    return True, f"Plugin {plugin_name}: {message}"
            
            except Exception as e:
                logger.error(f"Plugin {plugin_name} error: {e}")
                continue
        
        return False, f"All plugins failed for intent: {intent_type}"
    
    def get_plugin_info(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific plugin"""
        if plugin_name in self.plugins:
            return self.plugins[plugin_name].get_info()
        return None
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """List all loaded plugins"""
        return [plugin.get_info() for plugin in self.plugins.values()]
    
    def enable_plugin(self, plugin_name: str) -> bool:
        """Enable a plugin"""
        if plugin_name in self.plugins:
            self.plugins[plugin_name].enabled = True
            return True
        return False
    
    def disable_plugin(self, plugin_name: str) -> bool:
        """Disable a plugin"""
        if plugin_name in self.plugins:
            self.plugins[plugin_name].enabled = False
            return True
        return False
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a plugin"""
        if plugin_name in self.plugins:
            plugin = self.plugins[plugin_name]
            plugin.cleanup()
            
            # Remove from intent mappings
            for intent, names in self.plugin_intents.items():
                if plugin_name in names:
                    names.remove(plugin_name)
            
            # Remove empty intent mappings
            self.plugin_intents = {k: v for k, v in self.plugin_intents.items() if v}
            
            del self.plugins[plugin_name]
            self.loaded_count -= 1
            return True
        return False
    
    def reload_plugin(self, plugin_name: str) -> Tuple[bool, str]:
        """Reload a plugin"""
        if plugin_name not in self.plugins:
            return False, f"Plugin {plugin_name} not loaded"
        
        # Find plugin file
        plugin_file = PLUGINS_DIR / f"{plugin_name.lower()}.py"
        if not plugin_file.exists():
            return False, f"Plugin file not found: {plugin_file}"
        
        # Unload current plugin
        self.unload_plugin(plugin_name)
        
        # Reload plugin
        success, error = self._load_plugin(plugin_file)
        if success:
            return True, f"Plugin {plugin_name} reloaded successfully"
        else:
            return False, error or f"Failed to reload {plugin_name}"
    
    def cleanup_all(self):
        """Cleanup all plugins"""
        for plugin in self.plugins.values():
            try:
                plugin.cleanup()
            except Exception as e:
                logger.error(f"Error cleaning up plugin {plugin.name}: {e}")
        
        self.plugins.clear()
        self.plugin_intents.clear()
        self.loaded_count = 0