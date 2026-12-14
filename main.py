
import datetime
import os
import webbrowser

import pyautogui
import pyjokes
import pyttsx3
import pywhatkit as kit
import requests
import speech_recognition as sr
import wikipedia

# ---------------------------------------------------------
# Step 1: Keys (apni keys yahan daalo)
# ---------------------------------------------------------
API_KEY = "put your own api key"      # Gemini API key
URL = "put your gemini url"           # Gemini model ka generateContent URL
WEATHER_API_KEY = "put your own api key"   # OpenWeatherMap key
NEWS_API_KEY = "put your own api key"      # NewsAPI key


# ---------------------------------------------------------
# Step 2: Voice setup (Friday ki awaaz)
# ---------------------------------------------------------
engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")

# Agar system mein 2 voices hain to second wali use karo, warna pehli
if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)
elif len(voices) == 1:
    engine.setProperty("voice", voices[0].id)

engine.setProperty("rate", 150)    # speed thodi slow
engine.setProperty("volume", 1.0)  # volume 0 se 1 tak hota hai


def speak(text):
    print("Friday:", text)
    engine.say(text)
    engine.runAndWait()


# ---------------------------------------------------------
# Step 3: Sunna (microphone se command lena)
# ---------------------------------------------------------
def check_microphone():
    # Pehle check karo ki mic mila ya nahi (PyAudio install hona zaroori hai)
    try:
        names = sr.Microphone.list_microphone_names()
    except Exception:
        return False
    return len(names) > 0


def listen():
    # Return: text (sahi suna), "" (kuch nahi suna), None (mic hi kharab hai)
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening...")
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            except sr.WaitTimeoutError:
                # 5 second tak kuch nahi bola, to bas dobara suno
                return ""
    except (OSError, AttributeError):
        return None

    try:
        text = recognizer.recognize_google(audio, language="en-in")
        print("You said:", text)
        return text.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Internet problem. Please check your connection.")
        return ""


# ---------------------------------------------------------
# Step 4: Gemini chatbot
# ---------------------------------------------------------
def chat_with_gemini(prompt):
    if API_KEY.startswith("put") or URL.startswith("put"):
        return "Please set your Gemini API key and URL in the code first."

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY,   # pehle ye key use hi nahi ho rahi thi
    }
    data = {"contents": [{"parts": [{"text": prompt}]}]}

    try:
        response = requests.post(URL, headers=headers, json=data, timeout=15)
    except requests.exceptions.RequestException:
        return "Sorry, I could not connect to the internet."

    if response.status_code != 200:
        return "Sorry, Gemini gave an error. Please check your API key and URL."

    try:
        answer = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        answer = answer.replace("*", "")   # taaki Friday star-star na bole
        return answer
    except (KeyError, IndexError):
        return "Sorry, I got an unexpected reply."

def get_weather(city="Delhi"):
    WEATHER_API_KEY = "put your own api key"
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        data = requests.get(url).json()
        if data["cod"] != 200:
            speak("Sorry, I couldn't fetch the weather.")
            return
        desc  = data["weather"][0]["description"]
        temp  = data["main"]["temp"]
        hum   = data["main"]["humidity"]
        wind  = data["wind"]["speed"]
        speak(f"The weather in {city} is {desc}. Temperature {temp}°C, humidity {hum}%, wind {wind} m/s.")
    except Exception as e:
        speak("I couldn't retrieve the weather details.")
        print(f"[Error] {e}")

def play_song():
    speak("What song would you like to play?")
    song_name = listen()
    if song_name:
        kit.playonyt(song_name)
        speak(f"Playing {song_name} on YouTube.")
    else:
        speak("I couldn't understand the song name.")

def get_news():
    NEWS_API_KEY = "put your own api key"
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}"
    try:
        data     = requests.get(url).json()
        articles = data.get("articles", [])[:5]
        for article in articles:
            speak(article["title"])
    except Exception as e:
        speak("Couldn't fetch news.")
        print(f"[Error] {e}")

# ─────────────────────────────────────────────
#  MAIN LOOP
# ─────────────────────────────────────────────
def command_prompt():
    wishme()
    speak("Friday is online.")
    while True:
        command = listen()
        if not command:
            continue
        command = command.lower()

        if "open " in command:
            if not open_website(command):
                if not open_apps(command):
                    speak("Website or application not found.")
        elif "something funny" in command or "joke" in command:
            fun()
        elif "time" in command:
            show_time()
        elif "schedule" in command:
            schedule()
        elif "volume up" in command or "increase volume" in command:
            pyautogui.press("volumeup")
            speak("Volume increased.")
        elif "volume down" in command or "decrease volume" in command:
            pyautogui.press("volumedown")
            speak("Volume decreased.")
        elif "mute" in command:
            pyautogui.press("volumemute")
            speak("Muted.")
        elif "weather" in command:
            get_weather()
        elif "play song" in command:
            play_song()
        elif "take ss" in command or "screenshot" in command:
            take_screenshot()
        elif "news" in command:
            get_news()
        elif "exit" in command or "stop" in command:
            speak("Goodbye!")
            break
        else:
            response = chat_with_gemini(command)
            speak(response)

if __name__ == "__main__":
    command_prompt()
