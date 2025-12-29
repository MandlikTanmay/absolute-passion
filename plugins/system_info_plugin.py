"""
System Information Plugin
Provides detailed system information and monitoring capabilities
"""

import psutil
import platform
import logging
from typing import Dict, Any, List, Tuple
from datetime import datetime
from plugins.plugin_system import BasePlugin

logger = logging.getLogger(__name__)

class SystemInfoPlugin(BasePlugin):
    """Plugin for system information and monitoring"""
    
    def __init__(self):
        super().__init__()
        self.name = "SystemInfoPlugin"
        self.version = "1.2.0"
        self.description = "Provides detailed system information and monitoring"
        self.enabled = True
    
    def get_supported_intents(self) -> List[str]:
        """Return supported intent types"""
        return ["system_info", "system_monitor", "hardware_info"]
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute plugin functionality"""
        intent_type = intent_data.get("intent", "")
        action = intent_data.get("action", "")
        
        try:
            if intent_type == "system_info" or action == "system_info":
                return self._get_system_info()
            elif intent_type == "system_monitor" or "monitor" in action:
                return self._get_system_monitor()
            elif intent_type == "hardware_info" or action == "hardware_info":
                return self._get_hardware_info()
            else:
                return False, f"Unsupported action: {action}"
        
        except Exception as e:
            logger.error(f"SystemInfoPlugin error: {e}")
            return False, f"Plugin error: {str(e)}"
    
    def _get_system_info(self) -> Tuple[bool, str]:
        """Get basic system information"""
        try:
            info = []
            
            # Operating System
            info.append(f"🖥️ OS: {platform.system()} {platform.release()}")
            info.append(f"📋 Version: {platform.version()}")
            info.append(f"🏗️ Architecture: {platform.architecture()[0]}")
            info.append(f"💻 Machine: {platform.machine()}")
            info.append(f"🔧 Processor: {platform.processor()}")
            
            # System uptime
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            info.append(f"⏰ Uptime: {str(uptime).split('.')[0]}")
            
            # User information
            info.append(f"👤 User: {platform.node()}")
            
            return True, "\\n".join(info)
        
        except Exception as e:
            return False, f"Failed to get system info: {str(e)}"
    
    def _get_system_monitor(self) -> Tuple[bool, str]:
        """Get system monitoring information"""
        try:
            info = []
            
            # CPU Information
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            info.append(f"🔥 CPU Usage: {cpu_percent}%")
            info.append(f"⚙️ CPU Cores: {cpu_count}")
            if cpu_freq:
                info.append(f"📊 CPU Frequency: {cpu_freq.current:.0f} MHz")
            
            # Memory Information
            memory = psutil.virtual_memory()
            info.append(f"🧠 Memory Usage: {memory.percent}%")
            info.append(f"📈 Memory Total: {memory.total / (1024**3):.1f} GB")
            info.append(f"📉 Memory Available: {memory.available / (1024**3):.1f} GB")
            
            # Disk Information
            disk = psutil.disk_usage('C:')\n            info.append(f"💾 Disk Usage: {disk.percent:.1f}%")
            info.append(f"📀 Disk Total: {disk.total / (1024**3):.1f} GB")
            info.append(f"🆓 Disk Free: {disk.free / (1024**3):.1f} GB")
            
            # Network Information
            net_io = psutil.net_io_counters()
            info.append(f"📡 Bytes Sent: {net_io.bytes_sent / (1024**2):.1f} MB")
            info.append(f"📥 Bytes Received: {net_io.bytes_recv / (1024**2):.1f} MB")
            
            # Battery Information (if available)
            try:
                battery = psutil.sensors_battery()
                if battery:
                    status = "🔌 Charging" if battery.power_plugged else "🔋 Discharging"
                    info.append(f"🔋 Battery: {battery.percent}% ({status})")
            except:
                pass
            
            return True, "\\n".join(info)
        
        except Exception as e:
            return False, f"Failed to get system monitor info: {str(e)}"
    
    def _get_hardware_info(self) -> Tuple[bool, str]:
        """Get detailed hardware information"""
        try:
            info = []
            
            # CPU Details
            info.append("🔧 CPU Information:")
            info.append(f"  • Physical cores: {psutil.cpu_count(logical=False)}")
            info.append(f"  • Total cores: {psutil.cpu_count(logical=True)}")
            
            # CPU frequencies
            cpu_freq = psutil.cpu_freq()
            if cpu_freq:
                info.append(f"  • Max Frequency: {cpu_freq.max:.0f} MHz")
                info.append(f"  • Min Frequency: {cpu_freq.min:.0f} MHz")
            
            # Memory Details
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            info.append("\\n🧠 Memory Information:")
            info.append(f"  • Total RAM: {memory.total / (1024**3):.2f} GB")
            info.append(f"  • Used RAM: {memory.used / (1024**3):.2f} GB")
            info.append(f"  • Swap Total: {swap.total / (1024**3):.2f} GB")
            info.append(f"  • Swap Used: {swap.used / (1024**3):.2f} GB")
            
            # Disk Details
            info.append("\\n💾 Disk Information:")
            partitions = psutil.disk_partitions()
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    info.append(f"  • {partition.device}: {usage.total / (1024**3):.1f} GB")
                except PermissionError:
                    continue
            
            # Network Interfaces
            info.append("\\n📡 Network Interfaces:")
            net_if = psutil.net_if_addrs()
            for interface, addresses in net_if.items():
                info.append(f"  • {interface}")
                for addr in addresses:
                    if addr.family.name == 'AF_INET':
                        info.append(f"    - IPv4: {addr.address}")
            
            return True, "\\n".join(info)
        
        except Exception as e:
            return False, f"Failed to get hardware info: {str(e)}"
    
    def initialize(self) -> bool:
        """Initialize the plugin"""
        logger.info(f"Initializing {self.name} v{self.version}")
        return True
    
    def cleanup(self) -> bool:
        """Cleanup plugin resources"""
        logger.info(f"Cleaning up {self.name}")
        return True