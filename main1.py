from tkinter import *
from tkinter import ttk, messagebox, filedialog
import tkinter as tk
import speech_recognition as sr
import PyPDF2
import pyttsx3
import os
import threading
import asyncio
from gtts import gTTS
from playsound import playsound
import googletrans
from googletrans import Translator

# Initialize pyttsx3 engine
engine = pyttsx3.init()

framebg = "blue"
bodybg = "blue"

root = Tk()
root.title("Text Tool")
root.geometry("1030x570+290+140")
root.resizable(False, False)
root.config(bg="cyan")

# App Icon
image_icon = PhotoImage(file="Images/icon.png")
root.iconphoto(False, image_icon)

# Top Frame
Top_frame = Frame(root, bg=framebg, width=1100, height=130)
Top_frame.place(x=0, y=0)

logo_icon = PhotoImage(file="Images/icon.png")
Label(Top_frame, image=logo_icon, bg=framebg).place(x=40, y=20)
Label(Top_frame, text="TEXT TOOL", font="arial 20 bold", bg=framebg, fg="#fff").place(x=190, y=40)

# Text Areas
text_area = Text(root, font="robote 20", bg="#cbe7c2", relief=GROOVE, wrap=WORD)
text_area.place(x=40, y=140, width=600, height=200)

text_area2 = Text(root, font="robote 20", bg="#dddaf5", relief=GROOVE, wrap=WORD)
text_area2.place(x=40, y=360, width=600, height=200)

# Language Comboboxes
language = googletrans.LANGUAGES
languageV = list(language.values())

combo1 = ttk.Combobox(root, values=languageV, font="Roboto 10", state="r", width=10)
combo1.place(x=200, y=100)
combo1.set("ENGLISH")

combo = ttk.Combobox(root, values=languageV, font="Roboto 10", state="r", width=10)
combo.place(x=330, y=100)
combo.set("ENGLISH")

# Voice and Speed Labels and Controls
Label(root, text="VOICE", font="arial 15 bold", bg=bodybg, fg="white").place(x=700, y=200)
Label(root, text="SPEED", font="arial 15 bold", bg=bodybg, fg="white").place(x=700, y=250)

gender_combobox = ttk.Combobox(root, values=["Male", "Female"], font="arial 14", state="r", width=10)
gender_combobox.place(x=800, y=200)
gender_combobox.set("Female")

# Slider for Voice Speed
current_value = tk.DoubleVar()
def get_current_value():
    return '{: .2f}'.format(current_value.get())
def slider_changed(event):
    value_label.configure(text=get_current_value())

style = ttk.Style()
style.configure("TScale", background=bodybg)

slider = ttk.Scale(root, from_=30, to=250, orient="horizontal", command=slider_changed, variable=current_value)
slider.place(x=800, y=250)

value_label = ttk.Label(root, text=get_current_value())
value_label.place(x=905, y=255)

# Functions
def save_text():
    text = text_area.get("1.0", END)
    if text.strip():
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            with open(file_path, 'w') as file:
                file.write(text)
            messagebox.showinfo("Success", "Text saved successfully.")
    else:
        messagebox.showwarning("Warning", "Nothing to save.")

def upload_pdf():
    file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if file_path:
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                text_area.delete("1.0", END)
                text_area.insert(END, text)
            messagebox.showinfo("Success", "PDF uploaded successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

def recognize_speech():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        messagebox.showinfo("Info", "Please speak now...")
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio)
            text_area.insert(END, text)
        except sr.UnknownValueError:
            messagebox.showerror("Error", "Could not understand audio.")
        except sr.RequestError:
            messagebox.showerror("Error", "Could not request results from Google Speech Recognition service.")

def upload_audio():
    audio_file = filedialog.askopenfilename(filetypes=[("Audio Files", "*.mp3;*.wav")])
    if audio_file:
        try:
            playsound(audio_file)
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while playing the audio: {str(e)}")
    else:
        messagebox.showwarning("Warning", "No audio file selected.")

def speak_text():
    text = text_area.get("1.0", "end-1c")
    if text.strip():
        voice_gender = gender_combobox.get()
        voices = engine.getProperty('voices')
        if voice_gender == "Male":
            engine.setProperty('voice', voices[0].id)
        elif voice_gender == "Female":
            engine.setProperty('voice', voices[1].id)
        else:
            messagebox.showwarning("Warning", "Please select a valid voice gender.")
            return
        engine.setProperty('rate', current_value.get())
        engine.say(text)
        engine.runAndWait()
    else:
        messagebox.showwarning("Warning", "Please enter text to speak.")

async def translate_text_async():
    text = text_area.get("1.0", END)
    if text.strip():
        translator = Translator()
        language_from = combo1.get()
        language_to = combo.get()
        translated = await translator.translate(text, src=language_from, dest=language_to)
        text_area2.delete("1.0", END)
        text_area2.insert(END, translated.text)
    else:
        messagebox.showwarning("Warning", "No text to translate.")

def run_async_task():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(translate_text_async())

def start_translation():
    translation_thread = threading.Thread(target=run_async_task)
    translation_thread.start()

# PDF and Text Mode Button Logic
button_mode = True
choice = "text"

def changemode():
    global button_mode, choice
    if button_mode:
        choice = "PDF"
        mode.config(image=pdfmode, activebackground="white")
        button_mode = False
        upload_pdf()
    else:
        choice = "Text"
        mode.config(image=textmode, activebackground="white")
        button_mode = True
        text_area.delete("1.0", END)

# Buttons
speak_image = PhotoImage(file="Images/speak.png")
btn = Button(root, compound=LEFT, image=speak_image, width=130, bg=bodybg, bd=0, command=speak_text)
btn.place(x=700, y=300)

save_image = PhotoImage(file="Images/download.png")
save = Button(root, compound=LEFT, image=save_image, width=130, bg=bodybg, bd=0, command=save_text)
save.place(x=850, y=300)

pdfupload_image = PhotoImage(file="Images/pdfimage.png")
pdf_button = Button(root, image=pdfupload_image, bg=framebg, bd=0, command=upload_pdf)
pdf_button.place(x=700, y=57)

upload_audioimage = PhotoImage(file="Images/music.png")
upload_audiobutton = Button(root, image=upload_audioimage, bg=framebg, bd=0, command=upload_audio)
upload_audiobutton.place(x=630, y=57)

transimage = PhotoImage(file="Images/trans.png")
trans_button = Button(root, image=transimage, bg=framebg, bd=0, command=start_translation)
trans_button.place(x=550, y=60)

micimage = PhotoImage(file="Images/mic.png")
mic_button = Button(root, image=micimage, bg="#dddaf5", bd=0, command=recognize_speech)
mic_button.place(x=50, y=305)

# Mode Button
textmode = PhotoImage(file="Images/modeText.png")
pdfmode = PhotoImage(file="Images/modepdf.png")
mode = Button(root, image=textmode, bg=framebg, bd=0, command=changemode)
mode.place(x=780, y=40)

# Initial call to setup
slider.config(command=slider_changed)
value_label.configure(text=get_current_value())

root.mainloop()
