import psutil
import logging
import time
from typing import Dict, Any, Tuple, List
from .base_executor import BaseExecutor

logger = logging.getLogger(__name__)

class MonitorExecutor(BaseExecutor):
    """Executor for system monitoring operations"""
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute monitoring intent"""
        action = intent_data.get("action")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would execute monitoring action {action}"
        
        try:
            if action == "cpu_usage":
                return self._get_cpu_usage()
            elif action == "memory_usage":
                return self._get_memory_usage()
            elif action == "disk_usage":
                return self._get_disk_usage()
            elif action == "network_usage":
                return self._get_network_usage()
            elif action == "running_processes":
                return self._get_running_processes()
            elif action == "system_temperature":
                return self._get_system_temperature()
            elif action == "battery_status":
                return self._get_battery_status()
            else:
                return False, f"Unsupported monitoring action: {action}"
        
        except Exception as e:
            logger.error(f"Monitor executor error: {e}")
            return False, f"Monitoring operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"Monitoring action {action} executed")
    
    def _get_cpu_usage(self) -> Tuple[bool, str]:
        """Get current CPU usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            message = f"CPU Usage: {cpu_percent}%\n"
            message += f"CPU Cores: {cpu_count}\n"
            if cpu_freq:
                message += f"CPU Frequency: {cpu_freq.current:.2f} MHz"
            
            return True, message
        
        except Exception as e:
            return False, f"Failed to get CPU usage: {e}"
    
    def _get_memory_usage(self) -> Tuple[bool, str]:
        """Get current memory usage"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            message = f"Memory Usage: {memory.percent}%\n"
            message += f"Total: {memory.total / (1024**3):.2f} GB\n"
            message += f"Available: {memory.available / (1024**3):.2f} GB\n"
            message += f"Used: {memory.used / (1024**3):.2f} GB\n"
            message += f"Swap Usage: {swap.percent}%"
            
            return True, message
        
        except Exception as e:
            return False, f"Failed to get memory usage: {e}"
    
    def _get_disk_usage(self) -> Tuple[bool, str]:
        """Get disk usage for all drives"""
        try:
            disk_info = []
            partitions = psutil.disk_partitions()
            
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info.append(
                        f"Drive {partition.device}: "
                        f"{usage.percent:.1f}% used "
                        f"({usage.free / (1024**3):.2f} GB free)"
                    )
                except PermissionError:
                    continue
            
            return True, "\n".join(disk_info)
        
        except Exception as e:
            return False, f"Failed to get disk usage: {e}"
    
    def _get_network_usage(self) -> Tuple[bool, str]:
        """Get network usage statistics"""
        try:
            net_io = psutil.net_io_counters()
            
            message = f"Network Statistics:\n"
            message += f"Bytes Sent: {net_io.bytes_sent / (1024**2):.2f} MB\n"
            message += f"Bytes Received: {net_io.bytes_recv / (1024**2):.2f} MB\n"
            message += f"Packets Sent: {net_io.packets_sent}\n"
            message += f"Packets Received: {net_io.packets_recv}"
            
            return True, message
        
        except Exception as e:
            return False, f"Failed to get network usage: {e}"
    
    def _get_running_processes(self) -> Tuple[bool, str]:
        """Get list of running processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['cpu_percent'] > 1.0 or proc_info['memory_percent'] > 1.0:
                        processes.append(
                            f"{proc_info['name']} (PID: {proc_info['pid']}) - "
                            f"CPU: {proc_info['cpu_percent']:.1f}%, "
                            f"Memory: {proc_info['memory_percent']:.1f}%"
                        )
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Sort by CPU usage and take top 10
            processes.sort(key=lambda x: float(x.split('CPU: ')[1].split('%')[0]), reverse=True)
            top_processes = processes[:10]
            
            return True, "Top Resource-Using Processes:\n" + "\n".join(top_processes)
        
        except Exception as e:
            return False, f"Failed to get running processes: {e}"
    
    def _get_system_temperature(self) -> Tuple[bool, str]:
        """Get system temperature (if available)"""
        try:
            temps = psutil.sensors_temperatures()
            if not temps:
                return True, "Temperature sensors not available on this system"
            
            temp_info = []
            for name, entries in temps.items():
                for entry in entries:
                    temp_info.append(f"{name} - {entry.label or 'N/A'}: {entry.current}°C")
            
            return True, "System Temperatures:\n" + "\n".join(temp_info)
        
        except Exception as e:
            return False, f"Failed to get system temperature: {e}"
    
    def _get_battery_status(self) -> Tuple[bool, str]:
        """Get battery status (if available)"""
        try:
            battery = psutil.sensors_battery()
            if not battery:
                return True, "No battery detected (desktop system)"
            
            status = "Charging" if battery.power_plugged else "Discharging"
            message = f"Battery: {battery.percent}% ({status})"
            
            if battery.secsleft != psutil.POWER_TIME_UNLIMITED:
                hours, remainder = divmod(battery.secsleft, 3600)
                minutes = remainder // 60
                message += f"\nTime remaining: {hours}h {minutes}m"
            
            return True, message
        
        except Exception as e:
            return False, f"Failed to get battery status: {e}"