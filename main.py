# Friday - Simple Voice Assistant
# Install first:
# pip install pyttsx3 SpeechRecognition pyaudio pyautogui pyjokes wikipedia pywhatkit requests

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


# ---------------------------------------------------------
# Step 5: Chhote chhote functions
# ---------------------------------------------------------
def get_day_name():
    days = ["Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"]
    return days[datetime.datetime.today().weekday()]


def wish_me():
    hour = datetime.datetime.now().hour
    now_time = datetime.datetime.now().strftime("%I:%M %p")
    day = get_day_name()

    if hour < 12:
        speak(f"Good morning sir, it's {day} and the time is {now_time}.")
    elif hour < 17:
        speak(f"Good afternoon sir, it's {day} and the time is {now_time}.")
    else:
        speak(f"Good evening sir, it's {day} and the time is {now_time}.")


def show_time():
    now_time = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now_time}")


def tell_joke():
    speak(pyjokes.get_joke())


def take_screenshot():
    pyautogui.screenshot().save("screenshot.png")
    speak("Screenshot taken.")


def search_wikipedia(command):
    topic = command.replace("wikipedia", "").replace("search", "").replace("for", "").strip()
    if topic == "":
        speak("What should I search on Wikipedia?")
        return
    try:
        result = wikipedia.summary(topic, sentences=2)
        speak(result)
    except Exception:
        speak("Sorry, I couldn't find anything on Wikipedia.")


def tell_schedule():
    day = get_day_name().lower()

    week = {
        "monday": "Hey boss, today you have work from 9am to 5pm. After 6pm, do a little workout. Then, from 8pm to 10pm, work on personal projects or learn something new.",
        "tuesday": "Hey boss, today you have work from 9am to 5pm. After 6pm, do a little workout. Then, from 8pm to 10pm, focus on improving a skill or working on a side project.",
        "wednesday": "Hey boss, today you have work from 9am to 5pm. After 6pm, do a little workout. Then, from 8pm to 10pm, read a book, work on a project, or study something useful.",
        "thursday": "Hey boss, today you have work from 9am to 5pm. After 6pm, do a little workout. Then, from 8pm to 10pm, review your progress on your projects and plan for the next steps.",
        "friday": "Hey boss, today you have work from 9am to 5pm. After 6pm, relax a little. Then, from 8pm to 10pm, either socialize, watch something educational, or practice a hobby.",
        "saturday": "Hey boss, today is a free day! Spend at least 3 hours learning something new or working on a passion project. Do a workout at 7pm. After dinner, unwind, watch something informative, or read.",
        "sunday": "Boss, today is a rest day. No workout, but make sure to eat well and reflect on the past week. Spend some time planning and preparing for the upcoming week.",
    }

    speak(week[day])


# ---------------------------------------------------------
# Step 6: Websites aur Apps kholna
# ---------------------------------------------------------
websites = {
    "anime": "https://hianime.to/",
    "discord": "https://discord.com/",
    "type test": "https://www.typingtest.com/",
    "jiocinema": "https://www.jiocinema.com/",
    "snapchat": "https://web.snapchat.com/",
    "w3": "https://www.w3schools.com/",
    "fiverr": "https://www.fiverr.com/",
    "aifinder": "https://theresanaiforthat.com/",
    "mxplayer": "https://www.mxplayer.in/",
    "netflix": "https://www.netflix.com/in/",
    "c compiler": "https://www.programiz.com/c-programming/online-compiler/",
    "paper trading": "https://in.tradingview.com/chart/Ovn2F72s/?symbol=BITSTAMP%3ABTCUSD",
}

apps = {
    "instagram": "C:/Users/dilno/OneDrive/Desktop/Instagram.lnk",
    "brave": "C:/Users/dilno/OneDrive/Desktop/Brave.lnk",
    "spotify": "C:/Users/dilno/OneDrive/Desktop/Spotify.lnk",
    "whatsapp": "C:/Users/dilno/OneDrive/Desktop/WhatsApp.lnk",
    "youtube": "C:/Users/dilno/OneDrive/Desktop/YouTube.lnk",
    "vs code": "C:/Users/dilno/OneDrive/Desktop/Visual Studio Code.lnk",
    "store": "C:/Users/dilno/OneDrive/Desktop/Microsoft Store.lnk",
    "chrome": "C:/Users/Public/Desktop/Google Chrome.lnk",
    "microsoft edge": "C:/Users/Public/Desktop/Microsoft Edge.lnk",
    "copilot": "C:/Users/dilno/OneDrive/Desktop/Copilot.lnk",
    "chatgpt": "C:/Users/dilno/OneDrive/Desktop/ChatGPT.lnk",
    "github": "C:/Users/dilno/OneDrive/Desktop/GitHub.lnk",
    "camera": "C:/Users/dilno/OneDrive/Desktop/Camera.lnk",
    "linkedin": "C:/Users/dilno/OneDrive/Desktop/LinkedIn.lnk",
}


def open_website(command):
    for name in websites:
        if "open " + name in command:
            webbrowser.open(websites[name])
            speak("Opening " + name)
            return True
    return False


def open_app(command):
    for name in apps:
        if "open " + name in command:
            try:
                os.startfile(apps[name])
                speak("Opening " + name)
            except Exception:
                speak("Sorry, I couldn't open " + name)
            return True
    return False


# ---------------------------------------------------------
# Step 7: Weather, Gaana, News
# ---------------------------------------------------------
def get_weather(city="Delhi"):
    url = ("https://api.openweathermap.org/data/2.5/weather?q=" + city +
           "&appid=" + WEATHER_API_KEY + "&units=metric")
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        speak("I couldn't retrieve the weather details.")
        return

    # cod success par number 200 hota hai, error par kabhi kabhi string "404"
    if str(data.get("cod")) != "200":
        speak("Sorry, I couldn't fetch the weather.")
        return

    description = data["weather"][0]["description"]
    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    wind = data["wind"]["speed"]
    speak(f"The weather in {city} is {description}. Temperature {temp} degree Celsius, "
          f"humidity {humidity} percent, wind {wind} meters per second.")


def fix_command(command):
    # Google kabhi kabhi naam alag likhta hai (jaise "vscode"), unhe theek karte hain
    fixes = {
        "visual studio code": "vs code",
        "vscode": "vs code",
        "v s code": "vs code",
        "microsoft store": "store",
        "chat gpt": "chatgpt",
        "you tube": "youtube",
        "whats app": "whatsapp",
        "what's app": "whatsapp",
        "linked in": "linkedin",
        "git hub": "github",
        "open edge": "open microsoft edge",
    }
    for wrong, right in fixes.items():
        command = command.replace(wrong, right)
    return command


def play_song():
    speak("What song would you like to play?")
    song_name = listen()

    if song_name:
        speak("Playing " + song_name + " on YouTube.")
        kit.playonyt(song_name)
    else:
        speak("I couldn't understand the song name.")


def get_news():
    url = "https://newsapi.org/v2/top-headlines?country=in&apiKey=" + NEWS_API_KEY
    try:
        data = requests.get(url, timeout=10).json()
    except Exception:
        speak("Couldn't fetch news.")
        return

    articles = data.get("articles", [])[:5]
    if len(articles) == 0:
        speak("I couldn't find any news right now.")
        return

    speak("Here are the top headlines.")
    for article in articles:
        speak(article["title"])


# ---------------------------------------------------------
# Step 8: Main loop
# ---------------------------------------------------------
def main():
    if not check_microphone():
        print("Microphone nahi mila. 'pip install pyaudio' karo aur mic connect/allow karo.")
        return

    wish_me()
    speak("Friday is online.")

    while True:
        command = listen()

        if command is None:
            speak("I can't access the microphone. Please check it.")
            break

        if command == "":
            continue

        command = fix_command(command)
        words = command.split()

        if "open " in command:
            if open_website(command) or open_app(command):
                continue
            if command.startswith("open"):
                speak("Website or application not found.")
                continue
            # "how to open a bank account" jaisa sawal hai, Gemini ko do
            speak(chat_with_gemini(command))

        elif "something funny" in command or "joke" in command:
            tell_joke()

        elif "time" in words and len(words) <= 5:
            show_time()

        elif "schedule" in command:
            tell_schedule()

        elif "volume up" in command or "increase volume" in command:
            pyautogui.press("volumeup", presses=5)
            speak("Volume increased.")

        elif "volume down" in command or "decrease volume" in command:
            pyautogui.press("volumedown", presses=5)
            speak("Volume decreased.")

        elif "mute" in words:
            pyautogui.press("volumemute")
            speak("Muted.")

        elif "wikipedia" in command:
            search_wikipedia(command)

        elif "weather" in command:
            get_weather()

        elif "play song" in command:
            play_song()

        elif "take ss" in command or "screenshot" in command:
            take_screenshot()

        elif "news" in words:
            get_news()

        elif ("exit" in words or "stop" in words) and len(words) <= 3:
            speak("Goodbye!")
            break

        else:
            # Kuch match nahi hua to Gemini se pooch lo
            speak(chat_with_gemini(command))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nFriday closed.")
