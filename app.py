from flask import Flask, request, jsonify, render_template_string
from googletrans import Translator
import speech_recognition as sr
import os
import base64

app = Flask(__name__)

# Initialize translator
translator = Translator()


def translate_to_english(text):
    translation = translator.translate(text, dest='en')
    return translation.text


def text_to_sign_language(text):
    words = text.lower().split()
    gifs = []
    for word in words:
        gif_path = f"ISL_Gifs/{word}.gif"
        if os.path.exists(gif_path):
            with open(gif_path, 'rb') as gif_file:
                encoded_gif = base64.b64encode(gif_file.read()).decode('utf-8')
                gifs.append(f"data:image/gif;base64,{encoded_gif}")
        else:
            for letter in word:
                letter_gif = f"letters/{letter}.gif"
                if os.path.exists(letter_gif):
                    with open(letter_gif, 'rb') as gif_file:
                        encoded_gif = base64.b64encode(gif_file.read()).decode('utf-8')
                        gifs.append(f"data:image/gif;base64,{encoded_gif}")
    return gifs


@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Sign Language Translator</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(to bottom, #e6f2ff, #e6e6ff);
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }
            .container {
                background-color: white;
                padding: 2rem;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                max-width: 500px;
                width: 100%;
            }
            h1 {
                color: #4b0082;
                text-align: center;
            }
            input, button {
                width: 100%;
                padding: 0.5rem;
                margin-bottom: 1rem;
            }
            button {
                background-color: #4b0082;
                color: white;
                border: none;
                cursor: pointer;
            }
            button:hover {
                background-color: #380065;
            }
            #output {
                display: flex;
                flex-wrap: wrap;
                justify-content: center;
                margin-top: 1rem;
            }
            #output img {
                width: 100px;
                height: 100px;
                object-fit: cover;
                margin: 0.25rem;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Sign Language Translator</h1>
            <input type="text" id="inputText" placeholder="Enter text in Hindi or English">
            <button onclick="processText()">Translate</button>
            <button onclick="startRecording()" id="recordButton">Start Recording</button>
            <div id="output"></div>
        </div>
        <script>
            let mediaRecorder;
            let audioChunks = [];

            async function processText() {
                const text = document.getElementById('inputText').value;
                const response = await fetch('/api/process-text', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({text: text})
                });
                const data = await response.json();
                displayOutput(data.gifs);
            }

            function startRecording() {
                const button = document.getElementById('recordButton');
                if (button.textContent === 'Start Recording') {
                    navigator.mediaDevices.getUserMedia({audio: true})
                        .then(stream => {
                            mediaRecorder = new MediaRecorder(stream);
                            mediaRecorder.start();
                            audioChunks = [];
                            mediaRecorder.addEventListener("dataavailable", event => {
                                audioChunks.push(event.data);
                            });
                            mediaRecorder.addEventListener("stop", sendAudioToServer);
                            button.textContent = 'Stop Recording';
                        });
                } else {
                    mediaRecorder.stop();
                    button.textContent = 'Start Recording';
                }
            }

            async function sendAudioToServer() {
                const audioBlob = new Blob(audioChunks, {type: 'audio/webm'});
                const formData = new FormData();
                formData.append('audio', audioBlob, 'recording.webm');
                const response = await fetch('/api/process-audio', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                displayOutput(data.gifs);
            }

            function displayOutput(gifs) {
                const output = document.getElementById('output');
                output.innerHTML = '';
                gifs.forEach(gif => {
                    const img = document.createElement('img');
                    img.src = gif;
                    output.appendChild(img);
                });
            }
        </script>
    </body>
    </html>
    ''')


@app.route('/api/process-text', methods=['POST'])
def process_text():
    data = request.json
    text = data['text']

    # Translate to English if not already in English
    english_text = translate_to_english(text)

    # Convert to sign language
    sign_language_gifs = text_to_sign_language(english_text)

    return jsonify({'gifs': sign_language_gifs})


@app.route('/api/process-audio', methods=['POST'])
def process_audio():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if audio_file:
        recognizer = sr.Recognizer()
        with sr.AudioFile(audio_file) as source:
            audio_data = recognizer.record(source)
            try:
                text = recognizer.recognize_google(audio_data)
            except sr.UnknownValueError:
                return jsonify({'error': 'Could not understand audio'}), 400
            except sr.RequestError:
                return jsonify({'error': 'Could not request results'}), 500

        # Translate to English if not already in English
        english_text = translate_to_english(text)

        # Convert to sign language
        sign_language_gifs = text_to_sign_language(english_text)

        return jsonify({'gifs': sign_language_gifs})


if __name__ == '__main__':
    app.run(debug=True)

