#!/usr/bin/env python3
"""
AI Assistant - Main Window UI
Simple GUI interface for the AI assistant
"""

import sys
import logging
from typing import Optional
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
    QWidget, QPushButton, QTextEdit, QLineEdit, QLabel,
    QStatusBar, QMenuBar, QMenu, QMessageBox, QCheckBox
)
from PySide6.QtCore import QThread, Signal, QTimer
from PySide6.QtGui import QFont, QIcon, QAction
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import AIAssistant

logger = logging.getLogger(__name__)

class VoiceWorker(QThread):
    """Worker thread for voice processing"""
    voice_detected = Signal(str)
    status_changed = Signal(str)
    
    def __init__(self, assistant: AIAssistant):
        super().__init__()
        self.assistant = assistant
        self.running = False
    
    def run(self):
        """Run voice processing loop"""
        self.running = True
        while self.running:
            try:
                self.status_changed.emit("🎤 Listening...")
                voice_text = self.assistant.speech_handler.listen_for_speech()
                
                if voice_text:
                    self.voice_detected.emit(voice_text)
                    self.status_changed.emit("🔄 Processing...")
                else:
                    self.status_changed.emit("⏸️ No speech detected")
                
                self.msleep(100)  # Small delay
                
            except Exception as e:
                logger.error(f"Voice worker error: {e}")
                self.status_changed.emit(f"❌ Error: {str(e)}")
                self.msleep(1000)
    
    def stop(self):
        """Stop voice processing"""
        self.running = False
        self.quit()
        self.wait()

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.assistant = AIAssistant()
        self.voice_worker: Optional[VoiceWorker] = None
        self.voice_enabled = False
        
        self.init_ui()
        self.setup_connections()
        
        logger.info("Main window initialized")
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("AI Desktop Assistant")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout(central_widget)
        
        # Title
        title = QLabel("🤖 AI Desktop Assistant")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        # Command history display
        self.history_display = QTextEdit()
        self.history_display.setReadOnly(True)
        self.history_display.setFont(QFont("Consolas", 10))
        layout.addWidget(QLabel("Command History:"))
        layout.addWidget(self.history_display)
        
        # Command input section
        input_layout = QHBoxLayout()
        
        self.command_input = QLineEdit()
        self.command_input.setPlaceholderText("Type a command or use voice input...")
        self.command_input.setFont(QFont("Arial", 11))
        input_layout.addWidget(self.command_input)
        
        self.send_button = QPushButton("Send")
        self.send_button.setMinimumWidth(80)
        input_layout.addWidget(self.send_button)
        
        layout.addLayout(input_layout)
        
        # Control buttons
        control_layout = QHBoxLayout()
        
        self.voice_button = QPushButton("🎤 Start Voice")
        self.voice_button.setCheckable(True)
        control_layout.addWidget(self.voice_button)
        
        self.clear_button = QPushButton("Clear History")
        control_layout.addWidget(self.clear_button)
        
        self.dry_run_checkbox = QCheckBox("Dry Run Mode")
        self.dry_run_checkbox.setToolTip("Test commands without executing them")
        control_layout.addWidget(self.dry_run_checkbox)
        
        control_layout.addStretch()
        layout.addLayout(control_layout)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Menu bar
        self.create_menu_bar()
        
        # Apply styling
        self.apply_styles()
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Settings menu
        settings_menu = menubar.addMenu("Settings")
        
        voice_settings = QAction("Voice Settings", self)
        voice_settings.triggered.connect(self.show_voice_settings)
        settings_menu.addAction(voice_settings)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def apply_styles(self):
        """Apply custom styles to the interface"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 8px;
            }
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:checked {
                background-color: #ff6b6b;
            }
            QLabel {
                color: #333333;
            }
        """)
    
    def setup_connections(self):
        """Setup signal connections"""
        self.send_button.clicked.connect(self.send_command)
        self.command_input.returnPressed.connect(self.send_command)
        self.voice_button.clicked.connect(self.toggle_voice)
        self.clear_button.clicked.connect(self.clear_history)
    
    def send_command(self):
        """Send text command to assistant"""
        command = self.command_input.text().strip()
        if not command:
            return
        
        self.command_input.clear()
        self.add_to_history(f"👤 You: {command}")
        
        try:
            # Add dry run flag if enabled
            if self.dry_run_checkbox.isChecked():
                command += " (dry run)"
            
            success, message = self.assistant.process_text_command(command)
            
            if success:
                self.add_to_history(f"✅ Assistant: {message}")
                self.status_bar.showMessage("Command executed successfully")
            else:
                self.add_to_history(f"❌ Assistant: {message}")
                self.status_bar.showMessage("Command failed")
        
        except Exception as e:
            error_msg = f"Error processing command: {str(e)}"
            self.add_to_history(f"❌ Error: {error_msg}")
            self.status_bar.showMessage("Error occurred")
            logger.error(error_msg)
    
    def toggle_voice(self):
        """Toggle voice input on/off"""
        if not self.voice_enabled:
            self.start_voice_input()
        else:
            self.stop_voice_input()
    
    def start_voice_input(self):
        """Start voice input processing"""
        try:
            self.voice_worker = VoiceWorker(self.assistant)
            self.voice_worker.voice_detected.connect(self.process_voice_command)
            self.voice_worker.status_changed.connect(self.update_status)
            self.voice_worker.start()
            
            self.voice_enabled = True
            self.voice_button.setText("🔴 Stop Voice")
            self.voice_button.setChecked(True)
            self.add_to_history("🎤 Voice input started")
            
        except Exception as e:
            error_msg = f"Failed to start voice input: {str(e)}"
            self.add_to_history(f"❌ {error_msg}")
            self.status_bar.showMessage("Voice input failed")
            logger.error(error_msg)
    
    def stop_voice_input(self):
        """Stop voice input processing"""
        if self.voice_worker:
            self.voice_worker.stop()
            self.voice_worker = None
        
        self.voice_enabled = False
        self.voice_button.setText("🎤 Start Voice")
        self.voice_button.setChecked(False)
        self.add_to_history("🔇 Voice input stopped")
        self.status_bar.showMessage("Voice input stopped")
    
    def process_voice_command(self, voice_text: str):
        """Process voice command from worker thread"""
        self.add_to_history(f"🎤 Voice: {voice_text}")
        
        try:
            # Add dry run flag if enabled
            command = voice_text
            if self.dry_run_checkbox.isChecked():
                command += " (dry run)"
            
            success, message = self.assistant.process_voice_command(voice_text)
            
            if success:
                self.add_to_history(f"✅ Assistant: {message}")
                self.status_bar.showMessage("Voice command executed")
            else:
                self.add_to_history(f"❌ Assistant: {message}")
                self.status_bar.showMessage("Voice command failed")
        
        except Exception as e:
            error_msg = f"Error processing voice command: {str(e)}"
            self.add_to_history(f"❌ Error: {error_msg}")
            self.status_bar.showMessage("Voice processing error")
            logger.error(error_msg)
    
    def update_status(self, status: str):
        """Update status bar from worker thread"""
        self.status_bar.showMessage(status)
    
    def add_to_history(self, message: str):
        """Add message to command history display"""
        self.history_display.append(message)
        # Auto-scroll to bottom
        cursor = self.history_display.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.history_display.setTextCursor(cursor)
    
    def clear_history(self):
        """Clear command history display"""
        self.history_display.clear()
        self.add_to_history("📝 History cleared")
    
    def show_voice_settings(self):
        """Show voice settings dialog"""
        QMessageBox.information(
            self, 
            "Voice Settings", 
            "Voice settings configuration will be available in future updates."
        )
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About AI Desktop Assistant",
            "AI Desktop Assistant v1.0\n\n"
            "A simple desktop AI assistant with voice and text input.\n\n"
            "Features:\n"
            "• Voice command recognition\n"
            "• Text command processing\n"
            "• System automation\n"
            "• Dry run mode for testing"
        )
    
    def closeEvent(self, event):
        """Handle window close event"""
        if self.voice_enabled:
            self.stop_voice_input()
        
        # Clean up resources
        if hasattr(self.assistant, 'cleanup'):
            self.assistant.cleanup()
        
        event.accept()
        logger.info("Application closed")

def main():
    """Main application entry point"""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("AI Desktop Assistant")
    app.setApplicationVersion("1.0")
    
    # Set application icon if available
    icon_path = Path(__file__).parent / "assets" / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()