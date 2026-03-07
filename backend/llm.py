import os
from dotenv import load_dotenv
load_dotenv()
import json
import logging
from typing import Dict, Any, Optional
from prompts.instructions_prompt import SYSTEM_PROMPT
from config.settings import (
    GOOGLE_API_KEY, GOOGLE_MODEL, 
    GROK_API_KEY, GROK_MODEL,
    HUGGINGFACE_API_KEY, HUGGINGFACE_MODEL,
    PRIMARY_LLM_PROVIDER, LLM_TEMPERATURE, LLM_MAX_TOKENS
)

logger = logging.getLogger(__name__)


class LLMHandler:
    def __init__(self):
        self.primary_provider = PRIMARY_LLM_PROVIDER.lower()
        self.system_prompt = self._create_system_prompt()
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize available LLM providers"""
        self.providers = {}
        
        # Google Gemini
        if GOOGLE_API_KEY and GOOGLE_API_KEY != "your-google-api-key-here":
            try:
                import google.generativeai as genai
                genai.configure(api_key=GOOGLE_API_KEY)
                self.providers['google'] = genai
                logger.info("✓ Google Gemini initialized")
            except Exception as e:
                logger.warning(f"Google Gemini initialization failed: {e}")
        
        # Grok (xAI)
        if GROK_API_KEY and GROK_API_KEY != "your-grok-api-key-here":
            try:
                from xai_sdk import Client as XAIClient
                self.providers['grok'] = XAIClient(api_key=GROK_API_KEY)
                logger.info("✓ Grok (xAI) initialized")
            except Exception as e:
                logger.warning(f"Grok initialization failed: {e}")
        
        # Hugging Face
        if HUGGINGFACE_API_KEY and HUGGINGFACE_API_KEY != "your-huggingface-api-key-here":
            try:
                from huggingface_hub import InferenceClient
                self.providers['huggingface'] = InferenceClient(token=HUGGINGFACE_API_KEY)
                logger.info("✓ Hugging Face initialized")
            except Exception as e:
                logger.warning(f"Hugging Face initialization failed: {e}")
    
    def _create_system_prompt(self) -> str:
        """Get system prompt from external file"""
        return SYSTEM_PROMPT
    
    def process_command(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Legacy method for backward compatibility"""
        return self.parse_intent(user_input)

    def parse_intent(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Process user command and return structured intent using primary LLM"""
        try:
            # Try primary provider first
            result = self._call_primary_provider(user_input)
            if result:
                return result
            
            # Fallback to other available providers
            logger.warning(f"Primary provider ({self.primary_provider}) failed, trying alternatives...")
            for provider_name in ['google', 'grok', 'huggingface']:
                if provider_name != self.primary_provider and provider_name in self.providers:
                    logger.info(f"Trying {provider_name}...")
                    result = self._call_provider(provider_name, user_input)
                    if result:
                        return result
            
            # If all LLM providers fail, use fallback
            logger.warning("All LLM providers failed, using fallback processing")
            return self._fallback_processing(user_input)
                
        except Exception as e:
            logger.error(f"LLM processing error: {e}")
            return self._fallback_processing(user_input)
    
    def _call_primary_provider(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Call the primary LLM provider"""
        return self._call_provider(self.primary_provider, user_input)
    
    def _call_provider(self, provider: str, user_input: str) -> Optional[Dict[str, Any]]:
        """Call specific LLM provider"""
        try:
            if provider == 'google':
                return self._call_google(user_input)
            elif provider == 'grok':
                return self._call_grok(user_input)
            elif provider == 'huggingface':
                return self._call_huggingface(user_input)
        except Exception as e:
            logger.error(f"Error calling {provider}: {e}")
        return None
    
    def _call_google(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Call Google Gemini API"""
        try:
            import google.generativeai as genai
            
            model = genai.GenerativeModel(GOOGLE_MODEL)
            response = model.generate_content(
                f"{self.system_prompt}\n\nUser: {user_input}",
                generation_config=genai.types.GenerationConfig(
                    temperature=LLM_TEMPERATURE,
                    max_output_tokens=LLM_MAX_TOKENS,
                )
            )
            
            content = response.text.strip()
            logger.info(f"Google Gemini response: {content}")
            
            # Parse JSON response
            try:
                intent_data = json.loads(content)
                return intent_data
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from Google: {e}")
                return {"intent": "unknown", "message": "Invalid response format"}
        
        except Exception as e:
            logger.error(f"Google Gemini error: {e}")
            return None
    
    def _call_grok(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Call Grok (xAI) API"""
        try:
            from xai_sdk import Client as XAIClient
            
            client = XAIClient(api_key=GROK_API_KEY)
            response = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_input}
                ],
                model=GROK_MODEL,
                temperature=LLM_TEMPERATURE,
                max_tokens=LLM_MAX_TOKENS,
            )
            
            content = response.choices[0].message.content.strip()
            logger.info(f"Grok response: {content}")
            
            # Parse JSON response
            try:
                intent_data = json.loads(content)
                return intent_data
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from Grok: {e}")
                return {"intent": "unknown", "message": "Invalid response format"}
        
        except Exception as e:
            logger.error(f"Grok error: {e}")
            return None
    
    def _call_huggingface(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Call Hugging Face Inference API"""
        try:
            from huggingface_hub import InferenceClient
            
            client = InferenceClient(token=HUGGINGFACE_API_KEY)
            response = client.text_generation(
                f"{self.system_prompt}\n\nUser: {user_input}",
                max_new_tokens=LLM_MAX_TOKENS,
                temperature=LLM_TEMPERATURE,
            )
            
            content = response.strip()
            logger.info(f"Hugging Face response: {content}")
            
            # Parse JSON response
            try:
                # Extract JSON from response if wrapped in text
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    intent_data = json.loads(json_match.group())
                    return intent_data
                else:
                    return {"intent": "unknown", "message": "No JSON found in response"}
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from Hugging Face: {e}")
                return {"intent": "unknown", "message": "Invalid response format"}
        
        except Exception as e:
            logger.error(f"Hugging Face error: {e}")
            return None
    
    
    def _fallback_processing(self, user_input: str) -> Dict[str, Any]:
        """Simple fallback processing without LLM"""
        user_input = user_input.lower().strip()
        
        # Greetings
        if user_input in ["hello", "hi", "hey", "greetings"]:
            return {"intent": "unknown", "message": "Hello! How can I help you today?"}
        
        # Direct app names (without "open" keyword)
        app_map = {
            "chrome": "chrome", "browser": "chrome", "google chrome": "chrome",
            "youtube": "chrome", "google": "chrome",
            "notepad": "notepad", "calculator": "calculator", "calc": "calculator",
            "vscode": "vscode", "vs code": "vscode", "code": "vscode"
        }
        
        for keyword, app in app_map.items():
            if keyword == user_input or keyword in user_input:
                # If it's a website, open in browser
                if keyword in ["youtube", "google"]:
                    url = f"https://www.{keyword}.com"
                    return {"intent": "browser_control", "action": "open_url", "url": url, "requires_confirmation": False}
                # Otherwise launch app
                return {"intent": "app_launch", "application": app, "requires_confirmation": False}
        
        # App launch patterns with keywords
        if any(phrase in user_input for phrase in ["open", "launch", "start"]):
            if "chrome" in user_input or "browser" in user_input:
                return {"intent": "app_launch", "application": "chrome", "requires_confirmation": False}
            elif "vscode" in user_input or "vs code" in user_input:
                return {"intent": "app_launch", "application": "vscode", "requires_confirmation": False}
            elif "notepad" in user_input:
                return {"intent": "app_launch", "application": "notepad", "requires_confirmation": False}
            elif "calculator" in user_input or "calc" in user_input:
                return {"intent": "app_launch", "application": "calculator", "requires_confirmation": False}
            elif "youtube" in user_input:
                return {"intent": "browser_control", "action": "open_url", "url": "https://www.youtube.com", "requires_confirmation": False}
            elif "google" in user_input:
                return {"intent": "browser_control", "action": "open_url", "url": "https://www.google.com", "requires_confirmation": False}
        
        # Code generation patterns
        if "write code" in user_input or "python code" in user_input:
            if "addition" in user_input or "2 + 2" in user_input:
                return {
                    "intent": "code_generation",
                    "application": "vscode",
                    "language": "python",
                    "filename": "addition.py",
                    "code": "a = 2 + 2\nprint(a)",
                    "requires_confirmation": False
                }
        
        # System control patterns
        if "shutdown" in user_input:
            return {"intent": "system_control", "action": "shutdown", "requires_confirmation": True}
        elif "restart" in user_input:
            return {"intent": "system_control", "action": "restart", "requires_confirmation": True}
        elif "sleep" in user_input:
            return {"intent": "system_control", "action": "sleep", "requires_confirmation": True}
        elif "lock" in user_input:
            return {"intent": "system_control", "action": "lock", "requires_confirmation": True}
        
        # File operations
        if "search" in user_input and "file" in user_input:
            return {"intent": "search_operation", "query": "*", "search_type": "file", "location": "."}
        
        # System monitoring
        if "cpu" in user_input or "memory" in user_input or "disk" in user_input:
            metric = "cpu" if "cpu" in user_input else "memory" if "memory" in user_input else "disk"
            return {"intent": "system_monitor", "action": f"{metric}_usage"}
        
        # Todo management
        if "add task" in user_input or "todo" in user_input:
            return {"intent": "todo_management", "action": "add_task", "title": "New task", "priority": "medium"}
        
        # Calendar operations
        if "calendar" in user_input or "event" in user_input:
            return {"intent": "calendar_operation", "action": "list_events"}
        
        # App close patterns
        if "close" in user_input:
            if "chrome" in user_input:
                return {"intent": "app_close", "application": "chrome", "requires_confirmation": False}
            elif "vscode" in user_input:
                return {"intent": "app_close", "application": "vscode", "requires_confirmation": False}
        
        return {"intent": "unknown", "message": "Command not recognized"}