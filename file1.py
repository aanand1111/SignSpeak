import speech_recognition as sr
import numpy as np
import matplotlib.pyplot as plt
import os
from PIL import Image, ImageTk
from itertools import count
import tkinter as tk
import string
from easygui import buttonbox

# Set the working directory to the script's location
os.chdir(
    r'C:\Users\anush\OneDrive - Bharatividyapeeth\Important Doc 1111\final-project\kaggle\Automatic-Indian-Sign-Language-Translator-ISL-master\Automatic-Indian-Sign-Language-Translator-ISL-master')

# Function to handle the main logic
def func():
    r = sr.Recognizer()
    isl_gif = [
        'ahemdabad', 'any questions', 'whats up', 'banaras', 'village', 'dasara', 'december', 'hello',
        'hindu', 'mumbai', 'pakistan', 'what are you doing', 'what is your mobile number'
    ]  # List of available GIFs
    arr = list(string.ascii_lowercase)  # List of alphabets

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        while True:
            print("I am Listening")
            audio = r.listen(source)
            try:
                a = r.recognize_google(audio).lower()
                print('You Said:', a)

                # Remove punctuation
                for c in string.punctuation:
                    a = a.replace(c, "")

                # Check if user wants to exit
                if a in ['goodbye', 'good bye', 'bye']:
                    print("Time to say goodbye!")
                    break

                elif a in isl_gif:
                    # Class to load and display GIFs
                    class ImageLabel(tk.Label):
                        def load(self, im):
                            if isinstance(im, str):
                                im = Image.open(im)
                            self.frames = [ImageTk.PhotoImage(im.copy())]
                            try:
                                for _ in count(1):
                                    im.seek(_)
                                    self.frames.append(ImageTk.PhotoImage(im.copy()))
                            except EOFError:
                                pass

                            self.delay = im.info.get('duration', 100)
                            self.loc = 0  # Initialize loc attribute here
                            if len(self.frames) == 1:
                                self.config(image=self.frames[0])
                            else:
                                self.next_frame()

                        def next_frame(self):
                            if self.frames:
                                self.config(image=self.frames[self.loc])
                                self.loc = (self.loc + 1) % len(self.frames)
                                self.after(self.delay, self.next_frame)

                    # Display GIF for ISL
                    gif_path = rf'ISL_Gifs\{a}.gif'
                    if os.path.exists(gif_path):
                        root = tk.Tk()
                        lbl = ImageLabel(root)
                        lbl.pack()
                        lbl.load(gif_path)
                        root.mainloop()
                    else:
                        print(f"File {gif_path} not found. Please check the file path.")

                else:
                    # Display corresponding alphabet images
                    for char in a:
                        if char in arr:
                            image_path = rf'letters\{char}.jpg'
                            if os.path.exists(image_path):
                                img = Image.open(image_path)
                                plt.imshow(np.asarray(img))
                                plt.axis('off')
                                plt.show(block=False)
                                plt.pause(0.8)
                            else:
                                print(f"Image for {char} not found.")
                    plt.close()

            except sr.UnknownValueError:
                print("Could not understand audio")
            except Exception as e:
                print(f"Error: {e}")

# Main loop for user input
while True:
    image = "signlang.png"  # Ensure this file is in the same directory
    msg = "SignSpeak - INDIAN SIGN LANGUAGE GENERATOR"
    choices = ["Live Voice", "All Done!"]
    reply = buttonbox(msg, image=image, choices=choices)
    if reply == choices[0]:
        func()
    elif reply == choices[1]:
        break
