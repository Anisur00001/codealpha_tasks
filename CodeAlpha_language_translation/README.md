# Language Translation Tool

A Python-based desktop application for translating text between multiple languages using Google Translate API. Features a clean Tkinter GUI with optional clipboard and text-to-speech functionality.

## Features

- **Multi-language Translation**: Translate text between 20+ supported languages
- **User-Friendly Interface**: Clean, intuitive Tkinter-based GUI
- **Copy to Clipboard**: Easily copy translated text for use in other applications
- **Text-to-Speech**: Hear translations spoken aloud in the target language
- **Asynchronous Translation**: Non-blocking API calls keep the UI responsive
- **Comprehensive Error Handling**: Graceful handling of network issues, validation errors, and API failures

## Supported Languages

English, Spanish, French, German, Italian, Portuguese, Chinese (Simplified/Traditional), Japanese, Korean, Arabic, Russian, Hindi, Dutch, Polish, Turkish, Vietnamese, Thai, Indonesian, Swedish, and more.

## Requirements

- Python 3.8 or higher
- Internet connection (for translation API)
- Windows, macOS, or Linux

## Installation

### 1. Clone or Download the Repository

```bash
git clone <repository-url>
cd language-translator
```

### 2. Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### API Key (Optional)

The application uses the `deep-translator` library which works without an API key. However, if you want to use the official Google Cloud Translation API:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your API key:
   ```
   GOOGLE_TRANSLATE_API_KEY=your_api_key_here
   ```

3. Get an API key from [Google Cloud Console](https://console.cloud.google.com/)

## Usage

### Running the Application

```bash
python main.py
```

### Using the Application

1. **Enter Text**: Type or paste the text you want to translate in the input area
2. **Select Languages**: Choose the source language (language of your text) and target language (language to translate to)
3. **Translate**: Click the "Translate" button
4. **View Results**: The translated text will appear in the output area
5. **Optional Actions**:
   - Click "📋 Copy to Clipboard" to copy the translation
   - Click "🔊 Text-to-Speech" to hear the translation

### Example

```
Input: "Hello, how are you?"
Source Language: English (en)
Target Language: Spanish (es)
Output: "Hola, ¿cómo estás?"
```

## Project Structure

```
language-translator/
├── config/              # Configuration management
│   ├── __init__.py
│   └── config.py
├── controller/          # Application controller
│   ├── __init__.py
│   └── translation_controller.py
├── models/              # Data models
│   ├── __init__.py
│   └── translation_models.py
├── services/            # Translation service
│   ├── __init__.py
│   └── translation_service.py
├── ui/                  # User interface
│   ├── __init__.py
│   └── translator_window.py
├── utils/               # Utility functions
│   ├── __init__.py
│   ├── clipboard_util.py
│   └── tts_util.py
├── tests/               # Test suite
│   ├── __init__.py
│   ├── test_translation_models.py
│   ├── test_translation_service.py
│   ├── test_translation_controller.py
│   ├── test_clipboard_util.py
│   ├── test_translator_window.py
│   └── test_integration.py
├── .env.example         # Example environment configuration
├── .gitignore          # Git ignore rules
├── main.py             # Application entry point
├── requirements.txt    # Python dependencies
├── setup.py           # Package setup
└── README.md          # This file
```

## Running Tests

The project includes comprehensive unit tests, property-based tests, and integration tests.

### Run All Tests

```bash
python -m pytest tests/ -v
```

### Run Specific Test Files

```bash
# Unit tests for models
python -m pytest tests/test_translation_models.py -v

# Integration tests
python -m pytest tests/test_integration.py -v
```

### Run with Coverage

```bash
pip install pytest-cov
python -m pytest tests/ --cov=. --cov-report=html
```

## Troubleshooting

### Issue: "No module named 'deep_translator'"

**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Translation failed: Network error"

**Solutions**:
- Check your internet connection
- Verify firewall settings allow Python to access the internet
- Try again after a few moments (may be temporary API issue)

### Issue: "Clipboard feature not available"

**Solution**: Install pyperclip
```bash
pip install pyperclip
```

On Linux, you may also need:
```bash
# For X11
sudo apt-get install xclip

# For Wayland
sudo apt-get install wl-clipboard
```

### Issue: "Text-to-speech feature not available"

**Solution**: Install pyttsx3
```bash
pip install pyttsx3
```

On Linux, you may also need:
```bash
sudo apt-get install espeak
```

### Issue: Application window doesn't appear

**Solutions**:
- Ensure Tkinter is installed (usually comes with Python)
- On Linux: `sudo apt-get install python3-tk`
- Check the log file `translator.log` for detailed error messages

### Issue: "ModuleNotFoundError: No module named 'cgi'"

**Solution**: This occurs with Python 3.13+. The application has been updated to use `deep-translator` instead of `googletrans` to resolve this issue. Make sure you have the latest version of `requirements.txt`.

## Development

### Setting Up Development Environment

```bash
# Install development dependencies
pip install -r requirements.txt

# Install in editable mode
pip install -e .
```

### Code Style

The project follows PEP 8 style guidelines. Use tools like `black` or `flake8` for code formatting:

```bash
pip install black flake8
black .
flake8 .
```

### Adding New Languages

To add support for additional languages, update the `LANGUAGE_MAP` in `config/config.py`:

```python
LANGUAGE_MAP = {
    'en': 'English',
    'es': 'Spanish',
    'new_code': 'New Language Name',
    # ... more languages
}
```

## Architecture

The application follows the Model-View-Controller (MVC) pattern:

- **Model** (`models/`): Data structures for translation requests and responses
- **View** (`ui/`): Tkinter-based graphical user interface
- **Controller** (`controller/`): Coordinates between UI and services
- **Services** (`services/`): Translation API integration
- **Utils** (`utils/`): Helper functions for clipboard and TTS

### Key Design Decisions

1. **Asynchronous Translation**: API calls run in background threads to keep UI responsive
2. **Error Handling**: Comprehensive error handling at all layers with user-friendly messages
3. **Modular Design**: Clear separation of concerns for maintainability
4. **Optional Features**: Clipboard and TTS features degrade gracefully if unavailable

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Ensure all tests pass (`python -m pytest tests/`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Translation powered by [deep-translator](https://github.com/nidhaloff/deep-translator)
- Text-to-speech powered by [pyttsx3](https://github.com/nateshmbhat/pyttsx3)
- Clipboard operations powered by [pyperclip](https://github.com/asweigart/pyperclip)

## Support

For issues, questions, or suggestions:
- Check the [Troubleshooting](#troubleshooting) section
- Review the log file `translator.log` for detailed error information
- Open an issue on the project repository

## Changelog

### Version 1.0.0
- Initial release
- Multi-language translation support
- Tkinter GUI
- Copy to clipboard feature
- Text-to-speech feature
- Asynchronous API calls
- Comprehensive error handling
- Full test suite with property-based testing
