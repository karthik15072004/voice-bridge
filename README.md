# 🎙️ Voice Bridge

An AI-powered multilingual voice and video translation platform that translates speech, text, and videos into multiple Indian languages using Speech Recognition, Machine Translation, and Text-to-Speech technologies.

---

# 📖 Project Overview

Voice Bridge AI is an intelligent language translation platform designed to break communication barriers by translating English speech, text, and videos into regional Indian languages.

The system automatically:

- Extracts speech from videos
- Converts speech to text
- Translates text into the selected language
- Generates natural synthesized speech
- Produces a translated video with synchronized audio

The application also supports microphone input and direct text translation through an interactive Flask web interface.

---

# ✨ Features

## 🎥 Video Translation

- Upload MP4 videos
- Automatic speech extraction
- Speech-to-Text conversion
- AI Translation
- Text-to-Speech synthesis
- Generates translated video

---

## 🎤 Microphone Translation

- Record audio directly from browser
- Automatic speech recognition
- Instant language translation
- AI voice generation

---

## 📝 Text Translation

- Translate English text
- Multiple target languages
- Natural speech generation
- Creates translated video with synthesized voice

---

## 🌍 Supported Languages

Examples include:

- Telugu
- Hindi
- Tamil
- Kannada
- Malayalam
- Bengali
- Marathi

---

# 🚀 Features

- Video Translation
- Audio Translation
- Speech Recognition
- Text Translation
- Text-to-Speech
- AI Translation Pipeline
- Flask Web Dashboard
- Browser Audio Recording
- Demo Video Translation
- Real-Time Processing

---

# 🧠 AI Pipeline

The application follows this workflow:

```
Video
      │
      ▼
Extract Audio
      │
      ▼
Speech Recognition
      │
      ▼
Translate Text
      │
      ▼
Text-to-Speech
      │
      ▼
Merge Audio + Video
      │
      ▼
Translated Video
```

---

# 🛠️ Technology Stack

## Backend

- Python
- Flask

## Artificial Intelligence

- Speech Recognition
- Natural Language Processing
- Machine Translation
- Text-to-Speech

## Libraries

- MoviePy
- gTTS
- NumPy
- Pandas

## Frontend

- HTML
- CSS
- JavaScript

---

# 📂 Project Structure

```
voice-bridge/
│
├── app.py
├── run.py
├── verify_pipeline.py
├── requirements.txt
│
├── pipeline/
│
├── templates/
│
├── static/
│   ├── uploads/
│   ├── output/
│
├── data/
│
├── tests/
│
└── README.md
```

---

# 🚀 Installation

## Clone Repository

```bash
git clone https://github.com/karthik15072004/voice-bridge.git
```

---

## Navigate to Project

```bash
cd voice-bridge
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

---

## Activate Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux/macOS

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run Application

```bash
python app.py
```

or

```bash
python run.py
```

Open browser:

```
http://localhost:5000
```

---

# 🎯 Supported Input Types

### 🎥 Video Upload

- MP4

### 🎤 Microphone Recording

- Browser Audio

### 📝 Text Input

- English Text

---

# 📤 Output

- Extracted Audio
- Translated Text
- Synthesized Speech
- Final Translated Video

---

# 📊 Workflow

1. Upload Video / Audio / Text
2. Speech Recognition
3. Language Translation
4. Voice Synthesis
5. Video Generation
6. Download Output

---

# 🔮 Future Enhancements

- Real-Time Live Translation
- AI Voice Cloning
- Lip Synchronization
- Multi-Speaker Detection
- Subtitle Generation
- Cloud Deployment
- Mobile Application
- Sign Language Translation

---

# 📸 Screenshots

Include screenshots of:

- Home Page
- Video Upload
- Translation Output
- Audio Translation
- Generated Video

---

# 👨‍💻 Author

**Karthik Kumar**

M.Tech in Data Science

Vellore Institute of Technology (VIT), Vellore

GitHub:
https://github.com/karthik15072004

---

# ⭐ Support

If you like this project, give it a ⭐ on GitHub.

---

# 📜 License

This project is licensed under the MIT License.
