# Jarvis PA - Personal AI Assistant

A sophisticated voice-controlled AI assistant built with Python, featuring multi-language support and integration with Google's Gemini AI.

## Features

- **Voice Recognition**: Listens for wake words ("Jarvis", "Hey Jarvis", "Ok Jarvis") and processes voice commands
- **Multi-Language Support**: Responds in English, Hindi, and Punjabi with automatic language detection
- **AI Conversations**: Powered by Google's Gemini 2.0 Flash model for intelligent responses
- **System Control**: Shutdown, open applications, browse folders
- **Web Integration**: Search Google, open Chrome browser
- **Music Playback**: Play songs and playlists on YouTube
- **Interruptible Speech**: Can be stopped mid-sentence with voice commands

## Prerequisites

- Python 3.8 or higher
- Windows OS (configured for Windows-specific paths)
- Internet connection for AI responses and web features
- Microphone for voice input
- Speakers/headphones for audio output

## Dependencies

The following Python packages are required:

```
speech_recognition
pyttsx3
requests
python-dotenv
pywhatkit
langdetect
gtts
pygame
```

## Installation

1. **Clone or download the project**:
   ```bash
   git clone <repository-url>
   cd "Jarvis PA"
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   ```bash
   .venv\Scripts\activate  # On Windows
   ```

4. **Install dependencies**:
   ```bash
   pip install speech_recognition pyttsx3 requests python-dotenv pywhatkit langdetect gtts pygame
   ```

## Setup

### API Key Configuration

1. Get a Google Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

### Configuration

Edit the constants in `jarvis.py` to match your system:

```python
USERNAME = "ASUS"  # Change to your Windows username
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"  # Update if Chrome is installed elsewhere
```

## Usage

1. **Run the assistant**:
   ```bash
   python jarvis.py
   ```

2. **Wake the assistant** by saying one of the wake words:
   - "Jarvis"
   - "Hey Jarvis"
   - "Ok Jarvis"

3. **Give commands** such as:
   - "Jarvis, what is the weather today?"
   - "Jarvis, open Chrome"
   - "Jarvis, search for Python tutorials"
   - "Jarvis, play sad songs"
   - "Jarvis, shutdown" (requires confirmation)
   - "Jarvis, open folder Documents"

4. **Language-specific commands**:
   - "Jarvis, hello in Hindi" or "Jarvis, hindi mein namaste"
   - "Jarvis, hello in Punjabi" or "Jarvis, punjabi vich sat sri akal"

5. **Stop speech** by saying "stop", "band", or "ruko" while Jarvis is speaking

## Voice Commands

| Command | Description |
|---------|-------------|
| `shutdown` | Shutdown the computer (requires confirmation) |
| `open chrome` | Launch Google Chrome browser |
| `search for [query]` | Search Google for the specified query |
| `open folder [name]` | Open a user folder (e.g., "Documents", "Downloads") |
| `play [song name]` | Play a song on YouTube |
| `play [playlist]` | Play predefined playlists (sad songs, gym songs, etc.) |
| `exit/quit/stop/bye` | Stop the assistant |

## Troubleshooting

- **Microphone issues**: Ensure your microphone is enabled and set as default in Windows settings
- **API errors**: Verify your Gemini API key is correct and has sufficient quota
- **Audio playback**: Make sure pygame mixer is initialized properly (check for audio drivers)
- **Language detection**: Some languages may default to English if not in the allowed list

## Customization

### Adding New Playlists

Edit the `playlist_links` dictionary in `jarvis.py`:

```python
playlist_links = {
    "sad songs": "https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID",
    "gym songs": "https://www.youtube.com/playlist?list=YOUR_GYM_PLAYLIST_ID",
    "romantic songs": "https://www.youtube.com/playlist?list=YOUR_ROMANTIC_PLAYLIST_ID",
    "your_playlist": "https://www.youtube.com/playlist?list=YOUR_NEW_PLAYLIST_ID"
}
```

### Modifying Wake Words

Update the `JARVIS_NAMES` tuple:

```python
JARVIS_NAMES = ("jarvis", "hey jarvis", "ok jarvis", "your_custom_wake_word")
```

## License

This project is open-source. Feel free to modify and distribute.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## Disclaimer

This assistant requires an internet connection for AI responses and web features. Voice recognition accuracy may vary based on microphone quality and ambient noise. Always use voice commands responsibly, especially system control commands like shutdown.