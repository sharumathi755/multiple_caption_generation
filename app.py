import os
from flask import Flask, render_template, request
import whisper
from deep_translator import GoogleTranslator

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load Whisper model once
model = whisper.load_model("base")  # You can try "small" or "medium" for better accuracy

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return render_template('index.html', error="No file uploaded.")

    file = request.files['video']
    language_code = request.form.get('language')

    if file.filename == '':
        return render_template('index.html', error="No selected file.")

    # Save file
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    try:
        # Transcribe using Whisper
        result = model.transcribe(filepath)
        english_text = result['text']

        # Translate if needed
        if language_code == 'en':
            translated_text = english_text
        else:
            translated_text = GoogleTranslator(source='en', target=language_code).translate(english_text)

        return render_template('index.html', transcript=translated_text)

    except Exception as e:
        return render_template('index.html', error=f"Error: {str(e)}")

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(debug=True)


