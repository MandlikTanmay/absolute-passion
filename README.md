# AI Desktop Assistant

A comprehensive Windows desktop automation agent with voice recognition and GUI interface.

## Features

- **Voice Control**: Natural language voice commands with speech recognition
- **GUI Interface**: User-friendly desktop application with PySide6
- **System Automation**: Control applications, files, and system operations
- **Intent Recognition**: Smart command parsing and execution
- **Dry Run Mode**: Test commands safely before execution
- **Multi-modal Input**: Both text and voice command support

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd ai_assistant
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up OpenAI API key**:
   - Create a `.env` file in the project root
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=your_api_key_here
     ```

## Usage

### GUI Application (Recommended)

1. **Launch the GUI**:
   - Double-click `start_gui.bat` (Windows)
   - Or run: `python run_gui.py`

2. **Using the Interface**:
   - Type commands in the text input field
   - Click "🎤 Start Voice" for voice input
   - Use "Dry Run Mode" to test commands safely
   - View command history in the main display

### Command Line Interface

Run the assistant directly:
```bash
python main.py
```

## Supported Commands

### Application Control
- "open notepad" / "launch calculator"
- "close chrome" / "minimize all windows"
- "switch to [app name]"

### File Management
- "create file test.txt"
- "delete file old_document.doc"
- "open folder Documents"
- "copy file from A to B"

### System Operations
- "shutdown computer in 10 minutes"
- "lock screen" / "sleep computer"
- "set volume to 50%"
- "take screenshot"

### Developer Tools
- "open command prompt"
- "run git status"
- "start local server on port 8000"

### Browser Automation
- "open google.com"
- "search for python tutorials"
- "bookmark current page"

### Communication
- "send email to john@example.com"
- "schedule meeting for tomorrow 2pm"

## Configuration

### Voice Settings
- Microphone sensitivity can be adjusted in the GUI
- Language settings available in voice configuration
- Wake word detection (future feature)

### API Configuration
- OpenAI model selection in `config.py`
- Custom system prompts for different behaviors
- Rate limiting and timeout settings

## Project Structure

```
ai_assistant/
├── main.py                 # Main application entry point
├── run_gui.py             # GUI launcher
├── start_gui.bat          # Windows batch launcher
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── handlers/              # Core functionality modules
│   ├── __init__.py
│   ├── speech_handler.py  # Voice recognition and TTS
│   ├── intent_parser.py   # Command parsing and classification
│   └── action_executor.py # Command execution engine
├── frontend/              # GUI application
│   ├── __init__.py
│   └── main_window.py     # Main GUI window
└── README.md             # This file
```

## Development

### Adding New Commands

1. **Define Intent**: Add new intent patterns in `intent_parser.py`
2. **Implement Action**: Add execution logic in `action_executor.py`
3. **Test**: Use dry run mode to verify functionality

### Extending the GUI

The GUI is built with PySide6 and follows Qt patterns:
- Main window: `frontend/main_window.py`
- Worker threads for voice processing
- Signal/slot connections for UI updates

## Troubleshooting

### Common Issues

1. **Voice recognition not working**:
   - Check microphone permissions
   - Verify `speechrecognition` package installation
   - Test microphone with other applications

2. **GUI won't start**:
   - Install PySide6: `pip install PySide6`
   - Check Python version (3.8+ required)

3. **OpenAI API errors**:
   - Verify API key in `.env` file
   - Check internet connection
   - Ensure sufficient API credits

### Logging

Enable debug logging by setting environment variable:
```bash
set LOGLEVEL=DEBUG
python main.py
```

## Security Notes

- Commands are executed with current user privileges
- Dry run mode recommended for testing
- API keys stored in environment variables
- No sensitive data logged by default

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Future Enhancements

- [ ] Wake word detection
- [ ] Custom voice commands
- [ ] Plugin system for extensions
- [ ] Web interface
- [ ] Mobile companion app
- [ ] Advanced scheduling features
- [ ] Integration with more applications