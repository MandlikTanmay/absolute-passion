import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Tuple, List
from .base_executor import BaseExecutor
from config.settings import CALENDAR_PROVIDER, DEFAULT_REMINDER_MINUTES

logger = logging.getLogger(__name__)

class CalendarExecutor(BaseExecutor):
    """Executor for calendar operations"""
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute calendar operation intent"""
        action = intent_data.get("action")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute calendar action {action}"
        
        try:
            if action == "create_event":
                return self._create_event(intent_data)
            elif action == "delete_event":
                return self._delete_event(intent_data)
            elif action == "update_event":
                return self._update_event(intent_data)
            elif action == "list_events":
                return self._list_events(intent_data)
            elif action == "set_reminder":
                return self._set_reminder(intent_data)
            else:
                return False, f"Unsupported calendar action: {action}"
        
        except Exception as e:
            logger.error(f"Calendar executor error: {e}")
            return False, f"Calendar operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Calendar action {action} executed")
    
    def _create_event(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Create a calendar event"""
        title = intent_data.get("title", "")
        start_time = intent_data.get("start_time")
        end_time = intent_data.get("end_time")
        description = intent_data.get("description", "")
        reminder_minutes = intent_data.get("reminder_minutes", DEFAULT_REMINDER_MINUTES)
        
        if not title:
            return False, "Event title is required"
        
        if not start_time:
            return False, "Event start time is required"
        
        # Parse datetime if string
        if isinstance(start_time, str):
            try:
                start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            except ValueError:
                return False, "Invalid start time format"
        
        # Default end time to 1 hour after start if not provided
        if not end_time:
            end_time = start_time + timedelta(hours=1)
        elif isinstance(end_time, str):
            try:
                end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            except ValueError:
                return False, "Invalid end time format"
        
        try:
            if CALENDAR_PROVIDER.lower() == "outlook":
                return self._create_outlook_event(title, start_time, end_time, description, reminder_minutes)
            else:
                return self._create_generic_event(title, start_time, end_time, description)
        
        except Exception as e:
            return False, f"Failed to create event: {str(e)}"
    
    def _create_outlook_event(self, title: str, start_time: datetime, end_time: datetime, 
                            description: str, reminder_minutes: int) -> Tuple[bool, str]:
        """Create event in Outlook calendar"""
        try:
            import win32com.client
            
            outlook = win32com.client.Dispatch("Outlook.Application")
            appointment = outlook.CreateItem(1)  # 1 = olAppointmentItem
            
            appointment.Subject = title
            appointment.Start = start_time
            appointment.End = end_time
            appointment.Body = description
            
            if reminder_minutes > 0:
                appointment.ReminderSet = True
                appointment.ReminderMinutesBeforeStart = reminder_minutes
            
            appointment.Save()
            
            return True, f"Event '{title}' created for {start_time.strftime('%Y-%m-%d %H:%M')}"
        
        except ImportError:
            return self._create_generic_event(title, start_time, end_time, description)
        except Exception as e:
            return False, f"Outlook calendar error: {str(e)}"
    
    def _create_generic_event(self, title: str, start_time: datetime, end_time: datetime, 
                            description: str) -> Tuple[bool, str]:
        """Create event using generic calendar (opens default calendar app)"""
        try:
            import subprocess
            
            # Try to open Windows Calendar app
            subprocess.run(["start", "outlookcal:"], shell=True, check=True)
            return True, f"Calendar opened to create event '{title}'"
        
        except Exception as e:
            return False, f"Failed to open calendar: {str(e)}"
    
    def _delete_event(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Delete a calendar event"""
        # This would require event ID or search criteria
        return False, "Event deletion requires specific event identification"
    
    def _update_event(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Update a calendar event"""
        # This would require event ID or search criteria
        return False, "Event update requires specific event identification"
    
    def _list_events(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """List upcoming calendar events"""
        try:
            if CALENDAR_PROVIDER.lower() == "outlook":
                return self._list_outlook_events()
            else:
                return self._open_calendar()
        
        except Exception as e:
            return False, f"Failed to list events: {str(e)}"
    
    def _list_outlook_events(self) -> Tuple[bool, str]:
        """List events from Outlook calendar"""
        try:
            import win32com.client
            
            outlook = win32com.client.Dispatch("Outlook.Application")
            namespace = outlook.GetNamespace("MAPI")
            calendar = namespace.GetDefaultFolder(9)  # 9 = olFolderCalendar
            
            # Get events for next 7 days
            start_date = datetime.now()
            end_date = start_date + timedelta(days=7)
            
            # Create filter for date range
            filter_str = f"[Start] >= '{start_date.strftime('%m/%d/%Y')}' AND [Start] < '{end_date.strftime('%m/%d/%Y')}'"
            appointments = calendar.Items.Restrict(filter_str)
            appointments.Sort("[Start]")
            
            events = []
            for appointment in appointments:
                events.append({
                    "subject": appointment.Subject,
                    "start": appointment.Start,
                    "end": appointment.End,
                    "location": getattr(appointment, 'Location', '')
                })
            
            if events:
                event_summary = "Upcoming events (next 7 days):\\n"
                for event in events:
                    start_str = event["start"].strftime("%m/%d %H:%M")
                    location_str = f" at {event['location']}" if event['location'] else ""
                    event_summary += f"📅 {start_str} - {event['subject']}{location_str}\\n"
                return True, event_summary
            else:
                return True, "No upcoming events found"
        
        except ImportError:
            return self._open_calendar()
        except Exception as e:
            return False, f"Failed to list Outlook events: {str(e)}"
    
    def _open_calendar(self) -> Tuple[bool, str]:
        """Open default calendar application"""
        try:
            import subprocess
            
            if CALENDAR_PROVIDER.lower() == "outlook":
                subprocess.run(["outlook.exe", "/c", "ipm.appointment"], check=True)
                return True, "Outlook calendar opened"
            else:
                subprocess.run(["start", "outlookcal:"], shell=True, check=True)
                return True, "Default calendar opened"
        
        except Exception as e:
            return False, f"Failed to open calendar: {str(e)}"
    
    def _set_reminder(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Set a reminder (creates a simple calendar event)"""
        title = intent_data.get("title", "Reminder")
        start_time = intent_data.get("start_time")
        description = intent_data.get("description", "")
        
        if not start_time:
            return False, "Reminder time is required"
        
        # Create a short event for the reminder
        reminder_data = {
            "title": f"⏰ {title}",
            "start_time": start_time,
            "end_time": start_time,  # Same start and end time for reminder
            "description": description,
            "reminder_minutes": 0  # Immediate reminder
        }
        
        return self._create_event(reminder_data)