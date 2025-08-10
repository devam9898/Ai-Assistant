

import datetime
import time
import webbrowser
import pyttsx3
import pyautogui
import os
import sys
import json
import pickle
import numpy as np
import random
import psutil
import speech_recognition as sr
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences


with open("intents.json") as file:
    data = json.load(file)

model = load_model("chat_model.h5")

with open("tokenizer.pkl", "rb") as f:
    tokenizer = pickle.load(f)

with open("label_encoder.pkl", "rb") as encoder_file:
    label_encoder = pickle.load(encoder_file)

engine = pyttsx3.init("sapi5")
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.setProperty('rate', engine.getProperty('rate') - 50)
engine.setProperty('volume', min(engine.getProperty('volume') + 0.25, 1.0))

def speak(text):
    engine.say(text)
    engine.runAndWait()

def command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("🎤 Listening...", end="", flush=True)
        r.pause_threshold = 1.0
        r.phrase_time_limit = 10
        audio = r.listen(source)

    try:
        print(" Recognizing...", end="", flush=True)
        query = r.recognize_google(audio, language='en-in')
        print(f"👤 User said: {query}\n")
    except Exception:
        print(" Didn't catch that, please try again.")
        return "None"
    return query

def cal_day():
    day = datetime.datetime.today().weekday() + 1
    day_dict = {
        1: "Monday", 2: "Tuesday", 3: "Wednesday",
        4: "Thursday", 5: "Friday", 6: "Saturday", 7: "Sunday"
    }
    return day_dict.get(day, "Unknown Day")

def wishme():
    hour = int(datetime.datetime.now().hour)
    t = time.strftime("%I:%M %p")
    day = cal_day()
    if hour < 12:
        speak(f"Good Morning Devam, it's {day} and the time is {t}")
    elif hour < 16:
        speak(f"Good Afternoon Devam, it's {day} and the time is {t}")
    else:
        speak(f"Good Evening Devam, it's {day} and the time is {t}")

def social_media(command):
    command = command.lower()
    if 'facebook' in command:
        speak("Opening Facebook")
        webbrowser.open("https://www.facebook.com/")
    elif 'whatsapp' in command:
        speak("Opening WhatsApp Web")
        webbrowser.open("https://web.whatsapp.com/")
    elif 'youtube' in command:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com/")
    elif 'chrome' in command or 'google' in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com/")
    else:
        speak("I couldn't understand which website to open.")

def schedule():
    day = cal_day().lower()
    speak("Boss, here's today's schedule.")
    week = {
        "monday": "DSA and Communication Skills classes.",
        "tuesday": "C++ and BDT classes.",
        "wednesday": "C++ and Java classes.",
        "thursday": "DSA and Java classes.",
        "friday": "Salon appointment at 2:30 pm.",
        "saturday": "Client meeting at 4:00 pm.",
        "sunday": "Free day."
    }
    speak(week.get(day, "I couldn't find your schedule for today."))

def openApp(command):
    command = command.lower()
    if "calculator" in command:
        speak("Opening Calculator")
        os.startfile('C:\\Windows\\System32\\calc.exe')
    elif "notepad" in command:
        speak("Opening Notepad")
        os.startfile('C:\\Windows\\System32\\notepad.exe')
    elif "cmd" in command or "command prompt" in command:
        speak("Opening Command Prompt")
        os.startfile('C:\\Windows\\System32\\cmd.exe')
    else:
        speak("I couldn't find the application you asked for.")

def closeApp(command):
    command = command.lower()
    if "calculator" in command:
        os.system('taskkill /f /im calc.exe')
    elif "notepad" in command:
        speak("Closing Notepad")
        os.system('taskkill /f /im notepad.exe')
    elif "cmd" in command or "command prompt" in command:
        speak("Closing Command Prompt")
        os.system('taskkill /f /im cmd.exe')
    else:
        speak("I couldn't find the application you asked for.")

def condition():
    usage = str(psutil.cpu_percent())
    speak(f"CPU is at {usage} percent.")
    battery = psutil.sensors_battery()
    percentage = battery.percent
    speak(f"Boss, our system has {percentage} percent battery.")

if __name__ == "__main__":
    wishme()
   

    while True:
        query = command().lower()
     

        if "exit" in query or "quit" in query:
            speak("Goodbye Devam, see you soon!")
            sys.exit()

        elif any(site in query for site in ['facebook', 'whatsapp', 'youtube', 'chrome']) and "google" not in query:
            social_media(query)

        elif 'schedule' in query or 'timetable' in query:
            schedule()

        elif "volume up" in query:
            pyautogui.press("volumeup")
            speak("Volume increased")

        elif "volume down" in query:
            pyautogui.press("volumedown")
            speak("Volume decreased")

        elif "mute" in query:
            pyautogui.press("volumemute")
            speak("Volume muted")

        elif "open calculator" in query or "open notepad" in query or "open cmd" in query:
            openApp(query)

        elif "close calculator" in query or "close notepad" in query or "close cmd" in query:
            closeApp(query)

        elif "hey google" in query or "open edge" in query:
            speak("What should I search on Google?")
            search_query = command()
            if search_query and search_query.lower() != "none":
                speak(f"Searching Google for {search_query}")
                webbrowser.open(f"https://www.google.com/search?q={search_query}")
            else:
                speak("Sorry, I didn't catch that.")

        elif "system condition" in query:
            speak("Checking the system.")
            condition()

        elif any(q in query for q in ["what", "who", "how", "hi", "thank", "hello"]):
            padded_sequences = pad_sequences(
                tokenizer.texts_to_sequences([query]), maxlen=20, truncating='post'
            )
            predictions = model.predict(padded_sequences)
            tag = label_encoder.inverse_transform([np.argmax(predictions)])[0]

            for intent in data['intents']:
                if intent['tag'] == tag:
                    response = random.choice(intent['responses'])
                    print("Bot:", response)
                    speak(response)
                    break
