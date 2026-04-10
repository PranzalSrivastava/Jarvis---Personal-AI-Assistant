import speech_recognition as sr
import pyttsx3
import requests
import json
import re
import os
import subprocess
import webbrowser
import string
import time
from dotenv import load_dotenv
load_dotenv()
import pywhatkit
from langdetect import detect
from gtts import gTTS
import tempfile
import pygame
import threading

# === Configuration ===
def get_api_key():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise EnvironmentError("Please set the GEMINI_API_KEY in your .env file or system environment.")
    return key

API_KEY = get_api_key()
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
HEADERS = {"Content-Type": "application/json"}

# Constants
JARVIS_NAMES = ("jarvis", "hey jarvis", "ok jarvis")
USERNAME = "ASUS"  # CHANGE THIS TO YOUR WINDOWS USERNAME
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

recognizer = sr.Recognizer()
microphone = sr.Microphone()

# Global control flags
stop_flag = False
temp_path = None
allowed_langs = ['hi', 'en', 'pa']

# Initialize pygame mixer for audio playback
pygame.mixer.init()

def listen_for_stop_continuous():
    global stop_flag
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎙️ Listening for stop command... (say 'stop', 'band', or 'ruko')")
        while not stop_flag:
            try:
                # Check if mixer is initialized before calling get_busy()
                if not pygame.mixer.get_init():
                    print("⚠️ Mixer not initialized; stopping listener.")
                    break
                if not pygame.mixer.music.get_busy():
                    break

                audio = r.listen(source, timeout=3, phrase_time_limit=2)
                command = r.recognize_google(audio, language='en-IN').lower()
                print(f"🗣️ Heard: {command}")
                if any(keyword in command for keyword in ["stop", "band", "ruko"]):
                    print("🔇 Stop command detected!")
                    stop_flag = True
                    pygame.mixer.music.stop()
                    break
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except Exception as e:
                print(f"⚠️ Voice error: {e}")
                break

def speak(text):
    global stop_flag, temp_path
    stop_flag = False

    try:
        lang = detect(text)
        print(f"🌐 Detected language: {lang}")

        if lang not in allowed_langs:
            lang = 'en'
            print("❌ Unsupported language detected. Defaulting to English.")

        tts = gTTS(text=text, lang=lang)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            temp_path = fp.name
            tts.save(temp_path)

        # Load and play audio (mixer already initialized globally)
        pygame.mixer.music.load(temp_path)
        pygame.mixer.music.play()

        # Start background listener
        listener_thread = threading.Thread(target=listen_for_stop_continuous)
        listener_thread.daemon = True
        listener_thread.start()

        # Wait till audio ends or interrupted
        while pygame.mixer.music.get_busy() and not stop_flag:
            time.sleep(0.2)

        # Stop and unload to release the file
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

        # Join the listener thread to ensure it completes before cleanup
        listener_thread.join(timeout=1.0)  # Timeout to prevent hanging

    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        stop_flag = False
        if temp_path and os.path.exists(temp_path):
            time.sleep(0.5)  # Short delay to ensure file is released
            try:
                os.remove(temp_path)
            except PermissionError:
                print(f"⚠️ Could not delete {temp_path} immediately (in use). It will be cleaned up later.")
        # Do NOT quit mixer here; keep it initialized for future calls

def listen():
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.7)
        print("🎤 Listening...")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            print("⏳ Listening timed out.")
            return None

    try:
        print("🔍 Recognizing...")
        query = recognizer.recognize_google(audio)
        print("You said:", query)
        return query
    except Exception as e:
        print(f"Recognition error: {e}")
        return None

def clean_response(text):
    text = re.sub(r'\n', ' ', text)
    text = re.sub(r'[*_#>\[\]{}|]', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()

def chat_with_gemini(prompt: str) -> str:
    try:
        # Detect the language of the user's prompt
        prompt_lang = detect(prompt)
        print(f"🌐 Detected prompt language: {prompt_lang}")

        # Map to allowed response language (default to English)
        if prompt_lang == 'hi':
            response_lang = "Hindi"
        elif prompt_lang == 'pa':
            response_lang = "Punjabi"
        else:
            response_lang = "English"  # Default for any other detected language

        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {
                "parts": [{"text": f"You are Jarvis, an intelligent AI assistant. "
                                   "Respond with a touch of humor and natural conversation. "
                                   "You can interact fluently in English, Hindi, and Punjabi. "
                                   "Use Hinglish or mix Punjabi when appropriate for a more casual and friendly tone. "
                                   f"Always respond strictly in {response_lang}, matching the user's query language if it's Hindi or Punjabi, otherwise use English."
                                  }]
            }
        }

        url = f"{API_URL}?key={API_KEY}"
        response = requests.post(url, headers=HEADERS, json=body, timeout=10)
        response.raise_for_status()
        data = response.json()
        answer = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        return clean_response(answer)
    except requests.exceptions.HTTPError as http_err:
        print(f"❌ HTTP error: {http_err} - {response.text}")
        return "Permission denied or bad request to Gemini API."
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        return "Sorry, I couldn't reach the AI service."

# 💻 Control Functions
def shutdown():
    speak("Are you sure you want to shut down?")
    confirmation = listen()
    if confirmation and "yes" in confirmation.lower():
        speak("Shutting down the system.")
        os.system("shutdown /s /t 1")
    else:
        speak("Shutdown cancelled.")

def open_chrome():
    speak("Opening Chrome.")
    if os.path.exists(CHROME_PATH):
        subprocess.Popen([CHROME_PATH])
    else:
        speak("Could not find Chrome. Please install it or update the path.")

def search_google(query):
    speak(f"Searching Google for {query}")
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)

def open_folder(folder_name):
    folder = folder_name.strip(string.punctuation + " ").replace(" ", "")
    folder_path = os.path.join(f"C:\\Users\\{USERNAME}\\", folder)
    speak(f"Opening folder {folder}")
    if os.path.exists(folder_path):
        os.startfile(folder_path)
    else:
        speak("Sorry, I can't find that folder.")

playlist_links = {
    "sad songs": "https://www.youtube.com/playlist?list=PLFFyMei_d85XrjWX05u_o5ohRqxiIo6VE",
    "gym songs": "https://www.youtube.com/playlist?list=YOUR_GYM_PLAYLIST_ID",
    "romantic songs": "https://www.youtube.com/playlist?list=YOUR_ROMANTIC_PLAYLIST_ID"
}

brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
webbrowser.register('brave', None, webbrowser.BackgroundBrowser(brave_path))

def play_playlist(command):
    for keyword, url in playlist_links.items():
        if keyword in command:
            speak(f"Playing your {keyword}")
            webbrowser.get("brave").open_new_tab(url)
            return
    speak("No matching playlist found.")

def play_song_on_youtube(song_name):
    try:
        speak(f"Playing {song_name} on YouTube")
        pywhatkit.playonyt(song_name)
    except Exception as e:
        speak("Sorry, I couldn't play the song.")
        print("Error:", e)

# === Main Loop ===
if __name__ == "__main__":
    speak("Hello Pranzal, Jarvis is here!")

    while True:
        print("\n🕒 Waiting for wake word 'Jarvis'...")
        full_input = listen()
        if not full_input:
            continue

        full_input_lower = full_input.lower()

        if any(name in full_input_lower for name in JARVIS_NAMES):
            if "jarvis" in full_input_lower:
                command_part = full_input_lower.split("jarvis", 1)[-1].strip()
            else:
                command_part = ""

            cleaned_command = command_part.strip(string.punctuation + " ")

            if not cleaned_command:
                speak("Yes? What would you like me to do?")
                command_part = listen()
                if not command_part or not command_part.strip():
                    speak("Sorry, I didn't catch that.")
                    continue
                command_part = command_part.lower()
            else:
                command_part = cleaned_command

            print("Command received:", command_part)

            # === Command Routing ===
            if any(word in command_part for word in ["exit", "quit", "stop", "bye"]):
                speak("Goodbye! Have a great day.")
                break

            elif "shutdown" in command_part:
                shutdown()
                break

            elif "open chrome" in command_part:
                open_chrome()

            elif "search for" in command_part or "google" in command_part:
                search_query = (
                    command_part.replace("search for", "")
                    .replace("google", "")
                    .strip(string.punctuation + " ")
                )
                if search_query:
                    search_google(search_query)
                else:
                    speak("What should I search for?")

            elif "open folder" in command_part:
                folder = command_part.replace("open folder", "").strip()
                open_folder(folder)

            elif "play" in command_part:
                if "song" in command_part or "music" in command_part:
                    song = command_part.replace("play", "").replace("song", "").replace("music", "").strip()
                    play_song_on_youtube(song)
                else:
                    play_playlist(command_part)

            elif "in hindi" in command_part or "hindi mein" in command_part:
                response = chat_with_gemini(command_part + " (respond in Hindi)")
                speak(response)  # speak will now better detect Hindi/Hinglish

            elif "in punjabi" in command_part or "punjabi vich" in command_part:
                response = chat_with_gemini(command_part + " (respond in Punjabi using Gurmukhi script if possible)")
                speak(response)  # Improved detection for Punjabi

            elif "in english" in command_part:
                response = chat_with_gemini(command_part + " (respond in English)")
                speak(response)

            else:
                print("Calling Gemini API with:", command_part)
                response = chat_with_gemini(command_part)
                speak(response)
                if response:
                    print("Gemini API response:", response)
                else:
                    speak("I couldn't understand the response.")

    pygame.mixer.quit()  # Clean up mixer on script exit
