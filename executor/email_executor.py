import logging
import subprocess
import webbrowser
from typing import Dict, Any, Tuple, List
from .base_executor import BaseExecutor
from config.settings import EMAIL_CLIENT, EMAIL_TIMEOUT

logger = logging.getLogger(__name__)

class EmailExecutor(BaseExecutor):
    """Executor for email operations"""
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute email operation intent"""
        action = intent_data.get("action")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute email action {action}"
        
        try:
            if action == "send":
                return self._send_email(intent_data)
            elif action == "read":
                return self._read_emails(intent_data)
            elif action == "reply":
                return self._reply_email(intent_data)
            elif action == "search":
                return self._search_emails(intent_data)
            else:
                return False, f"Unsupported email action: {action}"
        
        except Exception as e:
            logger.error(f"Email executor error: {e}")
            return False, f"Email operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Email action {action} executed")
    
    def _send_email(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Send an email"""
        to_addresses = intent_data.get("to", [])
        subject = intent_data.get("subject", "")
        body = intent_data.get("body", "")
        
        if not to_addresses:
            return False, "No recipient addresses provided"
        
        try:
            if EMAIL_CLIENT.lower() == "outlook":
                return self._send_outlook_email(to_addresses, subject, body)
            else:
                return self._send_generic_email(to_addresses, subject, body)
        
        except Exception as e:
            return False, f"Failed to send email: {str(e)}"
    
    def _send_outlook_email(self, to_addresses: List[str], subject: str, body: str) -> Tuple[bool, str]:
        """Send email using Outlook"""
        try:
            import win32com.client
            
            outlook = win32com.client.Dispatch("Outlook.Application")
            mail = outlook.CreateItem(0)  # 0 = olMailItem
            
            mail.To = "; ".join(to_addresses)
            mail.Subject = subject
            mail.Body = body
            
            mail.Send()
            return True, f"Email sent to {', '.join(to_addresses)}"
        
        except ImportError:
            # Fallback to mailto URL
            return self._send_generic_email(to_addresses, subject, body)
        except Exception as e:
            return False, f"Outlook email failed: {str(e)}"
    
    def _send_generic_email(self, to_addresses: List[str], subject: str, body: str) -> Tuple[bool, str]:
        """Send email using default mail client via mailto"""
        try:
            import urllib.parse
            
            mailto_url = f"mailto:{','.join(to_addresses)}"
            params = []
            
            if subject:
                params.append(f"subject={urllib.parse.quote(subject)}")
            if body:
                params.append(f"body={urllib.parse.quote(body)}")
            
            if params:
                mailto_url += "?" + "&".join(params)
            
            webbrowser.open(mailto_url)
            return True, f"Email compose window opened for {', '.join(to_addresses)}"
        
        except Exception as e:
            return False, f"Generic email failed: {str(e)}"
    
    def _read_emails(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Read recent emails"""
        try:
            if EMAIL_CLIENT.lower() == "outlook":
                return self._read_outlook_emails()
            else:
                return self._open_email_client()
        
        except Exception as e:
            return False, f"Failed to read emails: {str(e)}"
    
    def _read_outlook_emails(self) -> Tuple[bool, str]:
        """Read emails from Outlook"""
        try:
            import win32com.client
            
            outlook = win32com.client.Dispatch("Outlook.Application")
            namespace = outlook.GetNamespace("MAPI")
            inbox = namespace.GetDefaultFolder(6)  # 6 = olFolderInbox
            
            messages = inbox.Items
            messages.Sort("[ReceivedTime]", True)  # Sort by received time, descending
            
            recent_emails = []
            for i, message in enumerate(messages):
                if i >= 5:  # Limit to 5 recent emails
                    break
                
                recent_emails.append({
                    "subject": message.Subject,
                    "sender": message.SenderName,
                    "received": str(message.ReceivedTime),
                    "unread": message.UnRead
                })
            
            if recent_emails:
                email_summary = "Recent emails:\\n"
                for email in recent_emails:
                    status = "📧" if email["unread"] else "📖"
                    email_summary += f"{status} {email['subject']} - {email['sender']}\\n"
                return True, email_summary
            else:
                return True, "No recent emails found"
        
        except ImportError:
            return self._open_email_client()
        except Exception as e:
            return False, f"Failed to read Outlook emails: {str(e)}"
    
    def _open_email_client(self) -> Tuple[bool, str]:
        """Open default email client"""
        try:
            if EMAIL_CLIENT.lower() == "outlook":
                subprocess.run(["outlook.exe"], check=True)
                return True, "Outlook opened"
            else:
                webbrowser.open("mailto:")
                return True, "Default email client opened"
        
        except Exception as e:
            return False, f"Failed to open email client: {str(e)}"
    
    def _reply_email(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Reply to an email (opens email client)"""
        return self._open_email_client()
    
    def _search_emails(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Search emails"""
        query = intent_data.get("search_query", "")
        
        if not query:
            return False, "No search query provided"
        
        try:
            if EMAIL_CLIENT.lower() == "outlook":
                return self._search_outlook_emails(query)
            else:
                return self._open_email_client()
        
        except Exception as e:
            return False, f"Email search failed: {str(e)}"
    
    def _search_outlook_emails(self, query: str) -> Tuple[bool, str]:
        """Search emails in Outlook"""
        try:
            import win32com.client
            
            outlook = win32com.client.Dispatch("Outlook.Application")
            namespace = outlook.GetNamespace("MAPI")
            inbox = namespace.GetDefaultFolder(6)
            
            # Search for emails containing the query
            filter_str = f"@SQL=\"urn:schemas:httpmail:subject\" LIKE '%{query}%' OR \"urn:schemas:httpmail:textdescription\" LIKE '%{query}%'"
            messages = inbox.Items.Restrict(filter_str)
            
            results = []
            for i, message in enumerate(messages):
                if i >= 10:  # Limit to 10 results
                    break
                
                results.append({
                    "subject": message.Subject,
                    "sender": message.SenderName,
                    "received": str(message.ReceivedTime)
                })
            
            if results:
                search_summary = f"Found {len(results)} emails matching '{query}':\\n"
                for email in results:
                    search_summary += f"📧 {email['subject']} - {email['sender']}\\n"
                return True, search_summary
            else:
                return True, f"No emails found matching '{query}'"
        
        except ImportError:
            return self._open_email_client()
        except Exception as e:
            return False, f"Outlook search failed: {str(e)}"