
import os
import re
import json
import time
import ctypes
import shutil
import threading
import subprocess
import webbrowser
import datetime
import platform

from pathlib import Path
from urllib.parse import quote

import pyttsx3
import speech_recognition as sr
import requests
import psutil
import pyautogui


# =====================================================
# MIKASA AI - CONFIGURATION
# =====================================================

APP_NAME = "Mikasa"

BASE_DIR = Path(__file__).resolve().parent

NOTES_FILE = BASE_DIR / "mikasa_notes.json"
REMINDERS_FILE = BASE_DIR / "mikasa_reminders.json"
HISTORY_FILE = BASE_DIR / "mikasa_history.json"

running = True

reminder_lock = threading.Lock()


# =====================================================
# TEXT TO SPEECH
# =====================================================

engine = pyttsx3.init()

voices = engine.getProperty("voices")

try:
    if len(voices) > 1:
        engine.setProperty("voice", voices[1].id)
    elif len(voices) > 0:
        engine.setProperty("voice", voices[0].id)
except Exception as e:
    print("Voice selection error:", e)

engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)


def log_history(role, message):

    try:
        history = []

        if HISTORY_FILE.exists():
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                history = json.load(file)

        history.append({
            "role": role,
            "message": str(message),
            "time": datetime.datetime.now().strftime(
                "%d-%m-%Y %I:%M:%S %p"
            )
        })

        # Keep latest 500 records
        history = history[-500:]

        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4)

    except Exception as e:
        print("History error:", e)


def mikasa_speak(text):

    print("\nMikasa:", text)

    log_history("Mikasa", text)

    try:
        engine.say(str(text))
        engine.runAndWait()

    except Exception as e:
        print("TTS Error:", e)


# =====================================================
# VOICE RECOGNITION
# =====================================================

recognizer = sr.Recognizer()


def listen():

    try:

        with sr.Microphone() as source:

            print("\nMikasa is listening...")
            print("Speak now...")

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=10
            )

        print("Processing...")

        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        print("You:", text)

        log_history("User", text)

        return text.lower().strip()

    except sr.WaitTimeoutError:
        print("No speech detected.")
        return ""

    except sr.UnknownValueError:
        print("Mikasa could not understand.")
        return ""

    except sr.RequestError as e:
        print("Speech recognition error:", e)
        mikasa_speak("Speech recognition internet problem.")
        return ""

    except Exception as e:
        print("Microphone error:", e)
        mikasa_speak("Please check your microphone.")
        return ""


# =====================================================
# TEXT INPUT
# =====================================================

def text_input():

    try:

        command = input("\nYou: ").strip().lower()

        if command:
            log_history("User", command)

        return command

    except (KeyboardInterrupt, EOFError):
        return "stop mikasa"


# =====================================================
# CHROME CONTROL
# =====================================================

def get_chrome_path():

    paths = [

        r"C:\Program Files\Google\Chrome\Application\chrome.exe",

        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",

        os.path.expandvars(
            r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
        )

    ]

    for path in paths:

        if os.path.exists(path):
            return path

    return None


def open_chrome(url=None):

    try:

        chrome = get_chrome_path()

        if chrome:

            if url:
                subprocess.Popen([chrome, url])
            else:
                subprocess.Popen([chrome])

        else:

            if url:
                webbrowser.open(url)
            else:
                webbrowser.open("https://www.google.com")

    except Exception as e:

        print("Browser error:", e)

        if url:
            webbrowser.open(url)


# =====================================================
# GOOGLE SEARCH
# =====================================================

def google_search(query):

    if not query:
        mikasa_speak("What should I search for?")
        return

    mikasa_speak("Searching Google for " + query)

    url = "https://www.google.com/search?q=" + quote(query)

    open_chrome(url)


# =====================================================
# YOUTUBE SEARCH
# =====================================================

def youtube_search(query):

    if not query:
        mikasa_speak("What should I search on YouTube?")
        return

    mikasa_speak("Searching YouTube for " + query)

    url = (
        "https://www.youtube.com/results?search_query="
        + quote(query)
    )

    open_chrome(url)


def play_song(song):

    if not song:
        mikasa_speak("Which song should I search for?")
        return

    mikasa_speak("Searching for " + song)

    youtube_search(song)


# =====================================================
# DATE AND TIME
# =====================================================

def tell_time():

    current_time = datetime.datetime.now().strftime(
        "%I:%M %p"
    )

    mikasa_speak("The current time is " + current_time)


def tell_date():

    today = datetime.datetime.now().strftime(
        "%d %B %Y"
    )

    mikasa_speak("Today's date is " + today)


def tell_day():

    today = datetime.datetime.now().strftime("%A")

    mikasa_speak("Today is " + today)


# =====================================================
# WEATHER
# =====================================================

def weather():

    try:

        response = requests.get(
            "https://wttr.in/?format=3",
            timeout=10
        )

        if response.status_code == 200:

            result = response.text.strip()

            print("Weather:", result)

            mikasa_speak("Current weather is " + result)

        else:

            mikasa_speak("Weather service is unavailable.")

    except Exception as e:

        print("Weather error:", e)

        mikasa_speak("I could not get weather information.")


# =====================================================
# VOLUME CONTROL
# =====================================================

def volume_up():

    mikasa_speak("Increasing volume.")

    for _ in range(5):

        ctypes.windll.user32.keybd_event(
            0xAF, 0, 0, 0
        )

        ctypes.windll.user32.keybd_event(
            0xAF, 0, 2, 0
        )


def volume_down():

    mikasa_speak("Decreasing volume.")

    for _ in range(5):

        ctypes.windll.user32.keybd_event(
            0xAE, 0, 0, 0
        )

        ctypes.windll.user32.keybd_event(
            0xAE, 0, 2, 0
        )


def mute_volume():

    mikasa_speak("Changing mute setting.")

    ctypes.windll.user32.keybd_event(
        0xAD, 0, 0, 0
    )

    ctypes.windll.user32.keybd_event(
        0xAD, 0, 2, 0
    )


# =====================================================
# BATTERY STATUS
# =====================================================

def battery_status():

    try:

        battery = psutil.sensors_battery()

        if battery is None:

            mikasa_speak("Battery information is unavailable.")
            return

        percent = battery.percent

        status = (
            "charging"
            if battery.power_plugged
            else "not charging"
        )

        mikasa_speak(
            f"Battery is {percent} percent and {status}."
        )

    except Exception as e:

        print("Battery error:", e)

        mikasa_speak("Unable to check battery.")


# =====================================================
# SYSTEM INFORMATION
# =====================================================

def system_information():

    try:

        cpu = psutil.cpu_percent(interval=1)

        ram = psutil.virtual_memory()

        disk = psutil.disk_usage(
            os.path.abspath(os.sep)
        )

        mikasa_speak(
            f"CPU usage is {cpu} percent."
        )

        mikasa_speak(
            f"RAM usage is {ram.percent} percent."
        )

        mikasa_speak(
            f"Disk usage is {disk.percent} percent."
        )

        mikasa_speak(
            "Your operating system is " + platform.system()
        )

        mikasa_speak(
            "Your processor is " + platform.processor()
        )

    except Exception as e:

        print("System error:", e)

        mikasa_speak("Unable to get system information.")


# =====================================================
# SCREENSHOT
# =====================================================

def take_screenshot():

    try:

        desktop = Path.home() / "Desktop"

        desktop.mkdir(exist_ok=True)

        filename = datetime.datetime.now().strftime(
            "mikasa_screenshot_%Y%m%d_%H%M%S.png"
        )

        path = desktop / filename

        image = pyautogui.screenshot()

        image.save(str(path))

        print("Screenshot saved:", path)

        mikasa_speak("Screenshot saved on your desktop.")

    except Exception as e:

        print("Screenshot error:", e)

        mikasa_speak("Unable to take screenshot.")


# =====================================================
# CLIPBOARD MANAGER
# =====================================================

def read_clipboard():

    try:

        import tkinter as tk

        root = tk.Tk()
        root.withdraw()

        try:
            content = root.clipboard_get()
        finally:
            root.destroy()

        if content:

            print("Clipboard:", content)

            mikasa_speak(
                "Your clipboard contains: " + content[:300]
            )

        else:

            mikasa_speak("Clipboard is empty.")

    except Exception as e:

        print("Clipboard error:", e)

        mikasa_speak("Unable to read clipboard.")


# =====================================================
# SMART FOLDER ACCESS
# =====================================================

def open_folder(folder_name):

    folders = {

        "downloads": Path.home() / "Downloads",

        "documents": Path.home() / "Documents",

        "desktop": Path.home() / "Desktop",

        "pictures": Path.home() / "Pictures",

        "music": Path.home() / "Music"

    }

    folder = folders.get(folder_name)

    if folder and folder.exists():

        os.startfile(str(folder))

        mikasa_speak(
            "Opening " + folder_name
        )

    else:

        mikasa_speak("Folder not found.")


# =====================================================
# SMART NOTES
# =====================================================

def load_notes():

    if not NOTES_FILE.exists():
        return []

    try:

        with open(NOTES_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except Exception:
        return []


def save_note(note):

    if not note:
        mikasa_speak("Please tell me your note.")
        return

    try:

        notes = load_notes()

        notes.append({

            "note": note,

            "date": datetime.datetime.now().strftime(
                "%d-%m-%Y %I:%M %p"
            )

        })

        with open(NOTES_FILE, "w", encoding="utf-8") as file:

            json.dump(notes, file, indent=4)

        mikasa_speak("Your note has been saved.")

    except Exception as e:

        print("Note error:", e)

        mikasa_speak("Unable to save note.")


def show_notes():

    notes = load_notes()

    if not notes:

        mikasa_speak("You have no saved notes.")
        return

    mikasa_speak(
        f"You have {len(notes)} saved notes."
    )

    for index, item in enumerate(notes, start=1):

        print(
            f"{index}. {item['note']} - {item['date']}"
        )

        mikasa_speak(
            f"Note {index}: {item['note']}"
        )


# =====================================================
# REMINDER SYSTEM
# =====================================================

def load_reminders():

    if not REMINDERS_FILE.exists():
        return []

    try:

        with open(REMINDERS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except Exception:
        return []


def save_reminders(reminders):

    with open(REMINDERS_FILE, "w", encoding="utf-8") as file:

        json.dump(reminders, file, indent=4)


def create_reminder(command):

    pattern = (
        r"remind(?: me)? in (\d+) "
        r"(seconds?|minutes?|hours?) to (.+)"
    )

    match = re.search(pattern, command)

    if not match:

        mikasa_speak(
            "Use this format: remind me in 10 minutes to study Java."
        )

        return

    amount = int(match.group(1))

    unit = match.group(2)

    message = match.group(3).strip()

    if amount <= 0 or amount > 100000:
        mikasa_speak("Please provide a valid reminder time.")
        return

    if unit.startswith("second"):
        seconds = amount

    elif unit.startswith("minute"):
        seconds = amount * 60

    else:
        seconds = amount * 3600

    reminder_time = time.time() + seconds

    reminder = {

        "message": message,

        "time": reminder_time,

        "completed": False

    }

    with reminder_lock:

        reminders = load_reminders()

        reminders.append(reminder)

        save_reminders(reminders)

    mikasa_speak(
        f"Reminder saved. I will remind you in {amount} {unit}."
    )


def reminder_worker():

    while True:

        try:

            with reminder_lock:

                reminders = load_reminders()

                current_time = time.time()

                updated = False

                for reminder in reminders:

                    if (
                        not reminder["completed"]
                        and current_time >= reminder["time"]
                    ):

                        reminder["completed"] = True

                        updated = True

                        message = reminder["message"]

                        print("\nREMINDER:", message)

                        mikasa_speak(
                            "Reminder. " + message
                        )

                if updated:
                    save_reminders(reminders)

        except Exception as e:

            print("Reminder error:", e)

        time.sleep(2)


def show_reminders():

    with reminder_lock:
        reminders = load_reminders()

    pending = [
        r for r in reminders
        if not r["completed"]
    ]

    if not pending:

        mikasa_speak("You have no pending reminders.")
        return

    mikasa_speak(
        f"You have {len(pending)} pending reminders."
    )

    for reminder in pending:

        reminder_date = datetime.datetime.fromtimestamp(
            reminder["time"]
        ).strftime("%d %B %I:%M %p")

        print(
            reminder["message"],
            "-",
            reminder_date
        )

        mikasa_speak(
            reminder["message"]
        )


# =====================================================
# CONVERSATION HISTORY
# =====================================================

def show_history():

    try:

        if not HISTORY_FILE.exists():

            mikasa_speak("No conversation history available.")
            return

        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not history:

            mikasa_speak("No conversation history available.")
            return

        print("\n========== MIKASA HISTORY ==========")

        for item in history[-20:]:

            print(
                item["time"],
                item["role"] + ":",
                item["message"]
            )

        print("====================================")

        mikasa_speak("Latest conversation history displayed.")

    except Exception as e:

        print("History error:", e)


# =====================================================
# OPEN APPLICATIONS
# =====================================================

def open_application(name):

    applications = {

        "notepad": "notepad.exe",

        "calculator": "calc.exe",

        "file explorer": "explorer.exe",

        "paint": "mspaint.exe"

    }

    if name == "vscode":

        vscode = shutil.which("code")

        if vscode:
            subprocess.Popen([vscode])
        else:
            mikasa_speak("VS Code was not found.")

        return

    application = applications.get(name)

    if application:

        try:

            subprocess.Popen(application)

            mikasa_speak("Opening " + name)

        except Exception as e:

            print("Application error:", e)

            mikasa_speak("Unable to open application.")


# =====================================================
# WINDOWS PC CONTROL
# =====================================================

def shutdown_pc():

    mikasa_speak(
        "Do you want to shutdown your computer? "
        "Type YES to confirm."
    )

    confirmation = input("Type YES to confirm: ").strip()

    if confirmation.upper() == "YES":

        mikasa_speak("Shutting down in five seconds.")

        subprocess.Popen(
            ["shutdown", "/s", "/t", "5"]
        )

    else:

        mikasa_speak("Shutdown cancelled.")


def restart_pc():

    mikasa_speak(
        "Do you want to restart your computer? "
        "Type YES to confirm."
    )

    confirmation = input("Type YES to confirm: ").strip()

    if confirmation.upper() == "YES":

        mikasa_speak("Restarting in five seconds.")

        subprocess.Popen(
            ["shutdown", "/r", "/t", "5"]
        )

    else:

        mikasa_speak("Restart cancelled.")


def cancel_shutdown():

    subprocess.Popen(
        ["shutdown", "/a"]
    )

    mikasa_speak("Shutdown cancelled.")


def lock_pc():

    mikasa_speak("Locking your computer.")

    ctypes.windll.user32.LockWorkStation()


def sleep_pc():

    mikasa_speak("Putting your computer to sleep.")

    ctypes.windll.powrprof.SetSuspendState(
        0, 1, 0
    )


# =====================================================
# BASIC LOCAL ASSISTANT RESPONSE
# =====================================================

def ask_ai(question):

    """
    No external LLM API or Ollama dependency.

    This is a basic local fallback.
    Connect your own_ai engine here when its interface is ready.
    """

    question = question.lower().strip()

    responses = {

        "hello": "Hello. How can I help you?",

        "hi": "Hi. I am Mikasa.",

        "who are you": "I am Mikasa, your desktop assistant.",

        "what is your name": "My name is Mikasa.",

        "how are you": "I am running properly.",

        "thank you": "You are welcome.",

        "thanks": "You are welcome.",

        "what can you do": "I can control desktop commands, manage notes, reminders and search the web."

    }

    answer = responses.get(question)

    if answer:

        mikasa_speak(answer)

    else:

        mikasa_speak(
            "I don't have a local answer for that yet. "
            "You can say search followed by your question."
        )


# =====================================================
# HELP
# =====================================================

def show_help():

    commands = [

        "Open Google",

        "Open YouTube",

        "Open Chrome",

        "Open ChatGPT",

        "Open Gmail",

        "Open Instagram",

        "Open WhatsApp",

        "Open Spotify",

        "Open VS Code",

        "Open Notepad",

        "Open Calculator",

        "Open File Explorer",

        "Search Java Spring Boot",

        "YouTube search Python",

        "Play song name",

        "What time is it",

        "What is today's date",

        "What day is today",

        "Weather",

        "Battery status",

        "System information",

        "Volume up",

        "Volume down",

        "Mute",

        "Take screenshot",

        "Read clipboard",

        "Open downloads",

        "Open documents",

        "Open desktop",

        "Save note learn Java",

        "Show notes",

        "Remind me in 10 minutes to study Java",

        "Show reminders",

        "Show history",

        "Lock computer",

        "Sleep computer",

        "Shutdown computer",

        "Restart computer",

        "Cancel shutdown",

        "Stop Mikasa"

    ]

    print("\n========== MIKASA COMMANDS ==========")

    for command in commands:
        print("-", command)

    print("=====================================")

    mikasa_speak(
        "I have displayed all available commands."
    )


# =====================================================
# COMMAND PROCESSING ENGINE
# =====================================================

def handle_command(command):

    global running

    command = command.lower().strip()

    if not command:
        return True

    print("\nCommand:", command)

    # STOP

    if command in [
        "stop",
        "stop mikasa",
        "goodbye mikasa",
        "exit mikasa"
    ]:

        mikasa_speak("Goodbye. Mikasa is stopping.")

        return False

    # HELP

    if (
        command in ["help", "help me"]
        or "what can you do" in command
        or "mikasa commands" in command
    ):

        show_help()
        return True

    # GREETING

    if command in ["hello", "hi", "hello mikasa", "hi mikasa"]:

        mikasa_speak("Hello. How can I help you?")
        return True

    # NOTES

    if command.startswith("save note "):

        save_note(command[len("save note "):].strip())
        return True

    if command in ["show notes", "read notes", "read my notes"]:

        show_notes()
        return True

    # REMINDERS

    if command.startswith("remind"):

        create_reminder(command)
        return True

    if command in ["show reminders", "my reminders"]:

        show_reminders()
        return True

    # HISTORY

    if command in ["show history", "conversation history"]:

        show_history()
        return True

    # SYSTEM INFORMATION

    if (
        "system information" in command
        or "computer status" in command
    ):

        system_information()
        return True

    # BATTERY

    if "battery" in command:

        battery_status()
        return True

    # SCREENSHOT

    if (
        "screenshot" in command
        or "capture screen" in command
    ):

        take_screenshot()
        return True

    # CLIPBOARD

    if "clipboard" in command:

        read_clipboard()
        return True

    # WEATHER

    if (
        "weather" in command
        or "temperature" in command
    ):

        weather()
        return True

    # TIME

    if "time" in command:

        tell_time()
        return True

    # DATE

    if "date" in command:

        tell_date()
        return True

    # DAY

    if command == "day" or "what day" in command:

        tell_day()
        return True

    # VOLUME

    if command in ["volume up", "increase volume"]:

        volume_up()
        return True

    if command in ["volume down", "decrease volume"]:

        volume_down()
        return True

    if command in ["mute", "mute volume"]:

        mute_volume()
        return True

    # SEARCH GOOGLE

    if command.startswith("search "):

        google_search(command[7:].strip())
        return True

    # YOUTUBE SEARCH

    if command.startswith("youtube search "):

        youtube_search(
            command[len("youtube search "):].strip()
        )

        return True

    # PLAY SONG

    if command.startswith("play "):

        song = command[len("play "):].strip()

        if song.startswith("song "):
            song = song[5:].strip()

        play_song(song)
        return True

    # OPEN WEBSITES

    websites = {

        "google": "https://www.google.com",

        "youtube": "https://www.youtube.com",

        "chatgpt": "https://chatgpt.com",

        "gmail": "https://mail.google.com",

        "instagram": "https://www.instagram.com",

        "whatsapp": "https://web.whatsapp.com",

        "spotify": "https://open.spotify.com"

    }

    for name, url in websites.items():

        if command in [
            f"open {name}",
            name
        ]:

            mikasa_speak("Opening " + name)

            open_chrome(url)

            return True

    # OPEN CHROME

    if command == "open chrome":

        mikasa_speak("Opening Chrome.")

        open_chrome()

        return True

    # OPEN APPLICATIONS

    if command in [
        "open vscode",
        "open vs code",
        "open visual studio code"
    ]:

        open_application("vscode")
        return True

    applications = [
        "notepad",
        "calculator",
        "file explorer",
        "paint"
    ]

    for application in applications:

        if command == "open " + application:

            open_application(application)
            return True

    # OPEN FOLDERS

    folders = [
        "downloads",
        "documents",
        "desktop",
        "pictures",
        "music"
    ]

    for folder in folders:

        if command == "open " + folder:

            open_folder(folder)
            return True

    # WINDOWS CONTROL

    if command in ["shutdown", "shutdown pc", "shutdown computer"]:

        shutdown_pc()
        return True

    if command in ["restart", "restart pc", "restart computer"]:

        restart_pc()
        return True

    if command in ["cancel shutdown", "abort shutdown"]:

        cancel_shutdown()
        return True

    if command in ["lock computer", "lock pc"]:

        lock_pc()
        return True

    if command in ["sleep computer", "sleep pc"]:

        sleep_pc()
        return True

    # FALLBACK

    ask_ai(command)

    return True


# =====================================================
# MAIN PROGRAM
# =====================================================

def main():

    global running

    print("\n====================================")
    print("       MIKASA AI ASSISTANT")
    print("====================================")

    mikasa_speak(
        "Hello. I am Mikasa."
    )

    mikasa_speak(
        "Your desktop assistant is ready."
    )

    # Reminder background thread

    reminder_thread = threading.Thread(
        target=reminder_worker,
        daemon=True
    )

    reminder_thread.start()

    # Select input mode

    print("\nSelect input mode:")
    print("1. Voice mode")
    print("2. Text mode")

    mode = input("Enter 1 or 2: ").strip()

    voice_mode = mode != "2"

    if voice_mode:

        mikasa_speak("Voice mode activated.")

    else:

        mikasa_speak("Text mode activated.")

    # Main loop

    while running:

        try:

            if voice_mode:

                command = listen()

            else:

                command = text_input()

            if not command:
                continue

            running = handle_command(command)

        except KeyboardInterrupt:

            mikasa_speak("Mikasa stopped.")
            break

        except Exception as e:

            print("Main loop error:", e)

            mikasa_speak(
                "Something went wrong. Please try again."
            )

    print("\n====================================")
    print("Mikasa stopped.")
    print("Program closed.")
    print("====================================")


# =====================================================
# START
# =====================================================

if __name__ == "__main__":

    main()
