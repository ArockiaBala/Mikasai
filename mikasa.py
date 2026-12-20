import pyttsx3
import webbrowser
import datetime
import speech_recognition as sr
from urllib.parse import quote
import subprocess
import ctypes
import os
import platform
import time
import requests

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None



engine = pyttsx3.init()

voices = engine.getProperty("voices")

try:
    if len(voices) > 1:
        engine.setProperty("voice", voices[1].id)
    elif len(voices) > 0:
        engine.setProperty("voice", voices[0].id)
except Exception:
    pass

engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)


def mikasa_speak(text):
    print("Mikasa:", text)

    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("TTS Error:", e)




client = None

if OpenAI is not None:

    try:

        if os.getenv("OPENAI_API_KEY"):
            client = OpenAI()

    except Exception as e:

        print("OpenAI setup error:", e)




def get_chrome_path():

    possible_paths = [

        r"C:\Program Files\Google\Chrome\Application\chrome.exe",

        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",

        os.path.expandvars(
            r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
        )
    ]

    for path in possible_paths:

        if os.path.exists(path):
            return path

    return None


def open_chrome(url=None):

    chrome_path = get_chrome_path()

    try:

        if chrome_path:

            if url:
                subprocess.Popen(
                    [chrome_path, url]
                )
            else:
                subprocess.Popen(
                    [chrome_path]
                )

        else:

            if url:
                webbrowser.open(url)
            else:
                webbrowser.open("https://www.google.com")

    except Exception as e:

        print("Browser error:", e)

        if url:
            webbrowser.open(url)


def listen():

    recognizer = sr.Recognizer()

    try:

        with sr.Microphone() as source:

            print("Mikasa is listening...")
            print("Speak now...")

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            try:

                audio = recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=10
                )

            except sr.WaitTimeoutError:

                print("No speech detected.")
                return ""

    except Exception as e:

        print("Microphone Error:", e)

        mikasa_speak(
            "Microphone problem. Please check your microphone."
        )

        return ""


    print("Processing...")

    try:

        text = recognizer.recognize_google(audio)

        print("You:", text)

        return text.lower().strip()


    except sr.UnknownValueError:

        print("Mikasa: I couldn't understand you.")

        return ""


    except sr.RequestError as e:

        print(
            "Speech recognition internet error:",
            e
        )

        mikasa_speak(
            "Speech recognition internet problem."
        )

        return ""


    except Exception as e:

        print(
            "Speech recognition error:",
            e
        )

        return ""



def ask_ai(question):

    try:
        mikasa_speak("Thinking...")

        response = ollama.chat(
            model="qwen2.5:3b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Mikasa, a helpful personal AI assistant. "
                        "Answer clearly and naturally. "
                        "Keep answers reasonably short because your answer "
                        "will be spoken using text to speech. "
                        "For programming questions, explain with simple examples."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        answer = response["message"]["content"].strip()

        print("AI:", answer)
        mikasa_speak(answer)

    except Exception as e:
        print("Ollama AI Error:", e)
        mikasa_speak(
            "Sorry bro, I could not connect to the local AI."
        )
def ask_ai(question):

    global client

    if client is None:

        mikasa_speak(
            "OpenAI API key is not configured."
        )

        print()
        print("Set your OPENAI_API_KEY environment variable.")
        print()

        return


    try:

        mikasa_speak("Thinking...")

        response = client.responses.create(

            model="gpt-5",

            instructions=(
                "You are Mikasa, a helpful personal AI assistant. "
                "Answer clearly and naturally. "
                "Keep answers reasonably short because "
                "your answer will be spoken using text to speech. "
                "For programming questions, explain with simple examples."
            ),

            input=question
        )

        answer = response.output_text.strip()

        print("AI:", answer)

        mikasa_speak(answer)


    except Exception as e:

        print("AI Error:", e)

        mikasa_speak(
            "Sorry bro, I could not connect to the AI."
        )



def volume_up():

    mikasa_speak(
        "Increasing volume."
    )

    for _ in range(5):

        ctypes.windll.user32.keybd_event(
            0xAF,
            0,
            0,
            0
        )

        ctypes.windll.user32.keybd_event(
            0xAF,
            0,
            2,
            0
        )


def volume_down():

    mikasa_speak(
        "Decreasing volume."
    )

    for _ in range(5):

        ctypes.windll.user32.keybd_event(
            0xAE,
            0,
            0,
            0
        )

        ctypes.windll.user32.keybd_event(
            0xAE,
            0,
            2,
            0
        )


def mute_volume():

    mikasa_speak(
        "Muting volume."
    )

    ctypes.windll.user32.keybd_event(
        0xAD,
        0,
        0,
        0
    )

    ctypes.windll.user32.keybd_event(
        0xAD,
        0,
        2,
        0
    )



def battery_status():

    try:

        import psutil

        battery = psutil.sensors_battery()

        if battery is None:

            mikasa_speak(
                "Battery information is not available."
            )

            return

        percent = battery.percent

        if battery.power_plugged:

            status = "charging"

        else:

            status = "not charging"

        mikasa_speak(
            f"Battery is {percent} percent and {status}."
        )


    except ImportError:

        mikasa_speak(
            "Please install psutil to check battery."
        )

        print(
            "Run: pip install psutil"
        )


    except Exception as e:

        print("Battery error:", e)

        mikasa_speak(
            "I could not check the battery."
        )



def take_screenshot():

    try:

        import pyautogui

    except ImportError:

        mikasa_speak(
            "Please install pyautogui first."
        )

        print(
            "Run: pip install pyautogui"
        )

        return


    try:

        desktop = os.path.join(
            os.path.expanduser("~"),
            "Desktop"
        )

        filename = datetime.datetime.now().strftime(
            "mikasa_screenshot_%Y%m%d_%H%M%S.png"
        )

        path = os.path.join(
            desktop,
            filename
        )

        image = pyautogui.screenshot()

        image.save(path)

        print(
            "Screenshot saved:",
            path
        )

        mikasa_speak(
            "Screenshot saved on your desktop."
        )


    except Exception as e:

        print("Screenshot error:", e)

        mikasa_speak(
            "I could not take the screenshot."
        )



def weather():

    try:

        response = requests.get(
            "https://wttr.in/?format=%C+%t",
            timeout=5
        )

        if response.status_code == 200:

            result = response.text.strip()

            print("Weather:", result)

            mikasa_speak(
                "Current weather is " + result
            )

        else:

            mikasa_speak(
                "I could not get the weather."
            )


    except Exception as e:

        print("Weather error:", e)

        mikasa_speak(
            "Weather service is unavailable."
        )



def play_song(song_name):

    if not song_name:

        mikasa_speak(
            "Which song should I play?"
        )

        return

    mikasa_speak(
        "Searching YouTube for " + song_name
    )

    url = (
        "https://www.youtube.com/results?search_query="
        + quote(song_name)
    )

    open_chrome(url)



def google_search(query):

    if not query:

        mikasa_speak(
            "What should I search for?"
        )

        return

    mikasa_speak(
        "Searching Google for " + query
    )

    url = (
        "https://www.google.com/search?q="
        + quote(query)
    )

    open_chrome(url)



def youtube_search(query):

    if not query:

        open_chrome(
            "https://www.youtube.com"
        )

        return

    mikasa_speak(
        "Searching YouTube for " + query
    )

    url = (
        "https://www.youtube.com/results?search_query="
        + quote(query)
    )

    open_chrome(url)

def shutdown_pc():

    mikasa_speak(
        "Are you sure you want to shutdown the computer? "
        "Say yes or no."
    )

    confirmation = listen()

    if "yes" in confirmation:

        mikasa_speak(
            "Shutting down the computer in five seconds."
        )

        subprocess.Popen(
            ["shutdown", "/s", "/t", "5"]
        )

    else:

        mikasa_speak(
            "Shutdown cancelled."
        )


def restart_pc():

    mikasa_speak(
        "Are you sure you want to restart the computer? "
        "Say yes or no."
    )

    confirmation = listen()

    if "yes" in confirmation:

        mikasa_speak(
            "Restarting the computer in five seconds."
        )

        subprocess.Popen(
            ["shutdown", "/r", "/t", "5"]
        )

    else:

        mikasa_speak(
            "Restart cancelled."
        )



def cancel_shutdown():

    subprocess.Popen(
        ["shutdown", "/a"]
    )

    mikasa_speak(
        "Shutdown cancelled."
    )


def show_help():

    mikasa_speak(
        "I can open Google, YouTube, Chrome, "
        "ChatGPT and Gmail."
    )

    mikasa_speak(
        "I can open VS Code, Notepad, Calculator "
        "and File Explorer."
    )

    mikasa_speak(
        "I can control volume, check battery, "
        "take screenshots and tell the weather."
    )

    mikasa_speak(
        "I can search Google and YouTube."
    )

    mikasa_speak(
        "I can play songs and answer questions using AI."
    )

    mikasa_speak(
        "I can shutdown or restart the computer."
    )


def handle_command(command):

    command = command.lower().strip()

    print()
    print("Command:", command)
    print()


    if (
        "stop mikasa" in command
        or "stop mika" in command
        or command == "stop"
        or "goodbye mikasa" in command
    ):

        mikasa_speak(
            "Okay bro. Goodbye."
        )

        return False


    if "open google" in command:

        mikasa_speak(
            "Opening Google."
        )

        open_chrome(
            "https://www.google.com"
        )

        return True


    if command == "open youtube" or command == "youtube":

        mikasa_speak(
            "Opening YouTube."
        )

        open_chrome(
            "https://www.youtube.com"
        )

        return True


    if "open chrome" in command:

        mikasa_speak(
            "Opening Chrome."
        )

        open_chrome()

        return True


    if "open chatgpt" in command:

        mikasa_speak(
            "Opening ChatGPT."
        )

        open_chrome(
            "https://chatgpt.com"
        )

        return True


    if "open gmail" in command:

        mikasa_speak(
            "Opening Gmail."
        )

        open_chrome(
            "https://mail.google.com"
        )

        return True


    if "open instagram" in command:

        mikasa_speak(
            "Opening Instagram."
        )

        open_chrome(
            "https://www.instagram.com"
        )

        return True


    if "open whatsapp" in command:

        mikasa_speak(
            "Opening WhatsApp."
        )

        open_chrome(
            "https://web.whatsapp.com"
        )

        return True


    if "open spotify" in command:

        mikasa_speak(
            "Opening Spotify."
        )

        open_chrome(
            "https://open.spotify.com"
        )

        return True


    if (
        "open vs code" in command
        or "open visual studio code" in command
    ):

        mikasa_speak(
            "Opening Visual Studio Code."
        )

        vscode_path = (
            r"C:\Users\arockia bala"
            r"\AppData\Local\Programs"
            r"\Microsoft VS Code\Code.exe"
        )

        try:

            if os.path.exists(vscode_path):

                subprocess.Popen(
                    vscode_path
                )

            else:

                subprocess.Popen(
                    "code"
                )

        except Exception:

            mikasa_speak(
                "VS Code could not be opened."
            )

        return True


    if "open notepad" in command:

        mikasa_speak(
            "Opening Notepad."
        )

        subprocess.Popen(
            "notepad.exe"
        )

        return True


    if (
        "open calculator" in command
        or "open calc" in command
    ):

        mikasa_speak(
            "Opening Calculator."
        )

        subprocess.Popen(
            "calc.exe"
        )

        return True


    if (
        "open file explorer" in command
        or "open explorer" in command
    ):

        mikasa_speak(
            "Opening File Explorer."
        )

        subprocess.Popen(
            "explorer.exe"
        )

        return True


    if command.startswith("search "):

        query = command[7:].strip()

        google_search(query)

        return True


    if command.startswith("youtube search "):

        query = command.replace(
            "youtube search ",
            "",
            1
        ).strip()

        youtube_search(query)

        return True


    if (
        command.startswith("play ")
        or command.startswith("play song ")
    ):

        if command.startswith("play song "):

            song = command.replace(
                "play song ",
                "",
                1
            ).strip()

        else:

            song = command.replace(
                "play ",
                "",
                1
            ).strip()

        play_song(song)

        return True


    if "time" in command:

        current_time = datetime.datetime.now().strftime(
            "%I:%M %p"
        )

        mikasa_speak(
            "The current time is "
            + current_time
        )

        return True


    if "date" in command:

        today = datetime.datetime.now().strftime(
            "%d %B %Y"
        )

        mikasa_speak(
            "Today's date is "
            + today
        )

        return True



    if command == "day" or "what day" in command:

        today = datetime.datetime.now().strftime(
            "%A"
        )

        mikasa_speak(
            "Today is "
            + today
        )

        return True


    if (
        "volume up" in command
        or "increase volume" in command
    ):

        volume_up()

        return True


    if (
        "volume down" in command
        or "decrease volume" in command
    ):

        volume_down()

        return True


    if "mute" in command:

        mute_volume()

        return True


    if (
        "battery" in command
        or "battery percentage" in command
    ):

        battery_status()

        return True

    if (
        "take screenshot" in command
        or "screenshot" in command
        or "capture screen" in command
    ):

        take_screenshot()

        return True


    if (
        "weather" in command
        or "temperature" in command
    ):

        weather()

        return True



    if (
        "shutdown computer" in command
        or "shutdown pc" in command
        or command == "shutdown"
    ):

        shutdown_pc()

        return True


    if (
        "restart computer" in command
        or "restart pc" in command
        or command == "restart"
    ):

        restart_pc()

        return True



    if (
        "cancel shutdown" in command
        or "abort shutdown" in command
    ):

        cancel_shutdown()

        return True



    if (
        "lock computer" in command
        or "lock pc" in command
    ):

        mikasa_speak(
            "Locking the computer."
        )

        ctypes.windll.user32.LockWorkStation()

        return True



    if (
        "sleep computer" in command
        or "sleep pc" in command
    ):

        mikasa_speak(
            "Putting the computer to sleep."
        )

        ctypes.windll.powrprof.SetSuspendState(
            0,
            1,
            0
        )
    ask_ai(command)

    return True
      


    if (
        "what can you do" in command
        or "help me" in command
        or "mikasa commands" in command
    ):

        show_help()

        return True


   
    if (
        "hello mikasa" in command
        or "hi mikasa" in command
        or command == "hello"
        or command == "hi"
    ):

        mikasa_speak(
            "Hello bro. How can I help you?"
        )

        return True


   

    ask_ai(command)

    return True



def main():

    mikasa_speak(
        "Hello, I am Mikasa."
    )

    mikasa_speak(
        "I am ready. You can directly give me commands."
    )

  

    running = True

    while running:

        command = listen()

        if not command:

            continue

        running = handle_command(command)

    print()
    print("Mikasa stopped.")
    print("Program closed.")


if __name__ == "__main__":

    main()