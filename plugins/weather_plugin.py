"""
Example Weather Plugin for AI Assistant
Demonstrates how to create custom plugins
"""

import requests
import logging
from typing import Dict, Any, List, Tuple
from plugins.plugin_system import BasePlugin

logger = logging.getLogger(__name__)

class WeatherPlugin(BasePlugin):
    """Example plugin for weather information"""
    
    def __init__(self):
        super().__init__()
        self.name = "WeatherPlugin"
        self.version = "1.0.0"
        self.description = "Provides weather information for specified locations"
        self.api_key = None  # Set your weather API key here
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    def get_supported_intents(self) -> List[str]:
        """Return list of intent types this plugin supports"""
        return ["weather_query", "custom_weather"]
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute weather plugin functionality"""
        try:
            intent_type = intent_data.get("intent", "")
            
            if intent_type in ["weather_query", "custom_weather"]:
                return self._get_weather(intent_data)
            else:
                return False, f"Unsupported intent: {intent_type}"
        
        except Exception as e:
            logger.error(f"Weather plugin error: {e}")
            return False, f"Weather plugin failed: {str(e)}"
    
    def _get_weather(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Get weather information for a location"""
        location = intent_data.get("location", "").strip()
        
        if not location:
            return False, "Location is required for weather information"
        
        # If no API key, return mock data
        if not self.api_key:
            return True, f"Mock weather for {location}: Sunny, 22°C (API key not configured)"
        
        try:
            # Make API request
            params = {
                "q": location,
                "appid": self.api_key,
                "units": "metric"
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract weather information
            temp = data["main"]["temp"]
            description = data["weather"][0]["description"]
            humidity = data["main"]["humidity"]
            city = data["name"]
            country = data["sys"]["country"]
            
            weather_info = (
                f"Weather in {city}, {country}: "
                f"{description.title()}, {temp}°C, "
                f"Humidity: {humidity}%"
            )
            
            return True, weather_info
        
        except requests.RequestException as e:
            return False, f"Failed to fetch weather data: {str(e)}"
        except KeyError as e:
            return False, f"Invalid weather data format: {str(e)}"
        except Exception as e:
            return False, f"Weather lookup failed: {str(e)}"
    
    def initialize(self) -> bool:
        """Initialize the weather plugin"""
        logger.info(f"Initializing {self.name}")
        
        # Check if requests library is available
        try:
            import requests
            return True
        except ImportError:
            logger.error("Weather plugin requires 'requests' library")
            return False
    
    def cleanup(self) -> bool:
        """Cleanup weather plugin resources"""
        logger.info(f"Cleaning up {self.name}")
        return True