import os
import sys

# Reconfigure stdout/stderr to support UTF-8 on Windows console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Prevent importing broken torch installation on host system
sys.modules['torch'] = None

import shutil
from flask import Flask, render_template, request, jsonify

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')

# Set upload and output folders
UPLOAD_FOLDER = os.path.join(app.static_folder, 'uploads')
OUTPUT_FOLDER = os.path.join(app.static_folder, 'output')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Avoid circular imports by importing after app is defined
from pipeline import run_translation_pipeline

@app.route('/')
def index():
    """
    Renders the web dashboard.
    """
    return render_template('index.html')

@app.route('/translate', methods=['POST'])
def translate():
    """
    Accepts video file upload and runs the translation pipeline.
    """
    if 'video' not in request.files:
        return jsonify({'status': 'failed', 'error': 'No video file provided'}), 400
        
    file = request.files['video']
    if file.filename == '':
        return jsonify({'status': 'failed', 'error': 'No video file selected'}), 400
        
    target_lang = request.form.get('target_lang', 'te')
    try:
        video_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(video_path)
        
        # Execute the pipeline
        result = run_translation_pipeline(
            video_path=video_path,
            output_dir=OUTPUT_FOLDER,
            web_static_dir=app.static_folder,
            target_lang=target_lang
        )
        
        # Prepend '/static/' prefix for web routing compatibility
        if result.get('web_translated_video'):
            result['web_translated_video'] = '/static/' + result['web_translated_video']
        if result.get('web_extracted_audio'):
            result['web_extracted_audio'] = '/static/' + result['web_extracted_audio']
        if result.get('web_synthesized_audio'):
            result['web_synthesized_audio'] = '/static/' + result['web_synthesized_audio']
            
        result['web_original_video'] = '/static/uploads/' + os.path.basename(video_path)
        return jsonify(result)
        
    except Exception as e:
        print(f"Translation error: {e}")
        return jsonify({'status': 'failed', 'error': str(e)}), 500

@app.route('/translate_demo', methods=['POST'])
def translate_demo():
    """
    Triggers translation on a preloaded sample English video.
    Generates the video first if it doesn't exist.
    """
    demo_video_path = os.path.join(UPLOAD_FOLDER, 'demo_sample.mp4')
    
    # Generate the sample demo video if not present
    if not os.path.exists(demo_video_path):
        try:
            print("Demo video not found. Generating sample demo video...")
            generate_demo_video(demo_video_path)
        except Exception as e:
            return jsonify({'status': 'failed', 'error': f"Failed to generate demo video: {str(e)}"}), 500
            
    target_lang = request.form.get('target_lang') or request.args.get('target_lang')
    if not target_lang and request.is_json:
        target_lang = request.json.get('target_lang')
    if not target_lang:
        target_lang = 'te'
        
    try:
        # Run pipeline
        result = run_translation_pipeline(
            video_path=demo_video_path,
            output_dir=OUTPUT_FOLDER,
            web_static_dir=app.static_folder,
            target_lang=target_lang
        )
        
        # Prepend '/static/' prefix for web routing compatibility
        if result.get('web_translated_video'):
            result['web_translated_video'] = '/static/' + result['web_translated_video']
        if result.get('web_extracted_audio'):
            result['web_extracted_audio'] = '/static/' + result['web_extracted_audio']
        if result.get('web_synthesized_audio'):
            result['web_synthesized_audio'] = '/static/' + result['web_synthesized_audio']
            
        result['web_original_video'] = '/static/uploads/demo_sample.mp4'
        return jsonify(result)
        
    except Exception as e:
        print(f"Demo Translation error: {e}")
        return jsonify({'status': 'failed', 'error': str(e)}), 500

@app.route('/translate_text', methods=['POST'])
def translate_text():
    """
    Accepts raw English text input, translates it to target Indic language,
    synthesizes speech, and compiles a template background MP4 video.
    """
    target_lang = request.form.get('target_lang') or request.args.get('target_lang')
    text = request.form.get('text', '').strip()
    
    if not text and request.is_json:
        data = request.get_json() or {}
        text = data.get('text', '').strip()
        target_lang = target_lang or data.get('target_lang')
        
    if not target_lang:
        target_lang = 'te'
        
    if not text:
        return jsonify({'status': 'failed', 'error': 'No text provided'}), 400
        
    try:
        # Run pipeline in text-only mode
        result = run_translation_pipeline(
            video_path=None,
            output_dir=OUTPUT_FOLDER,
            web_static_dir=app.static_folder,
            target_lang=target_lang,
            text_input=text
        )
        
        # Prepend '/static/' prefix for web routing compatibility
        if result.get('web_translated_video'):
            result['web_translated_video'] = '/static/' + result['web_translated_video']
        if result.get('web_extracted_audio'):
            result['web_extracted_audio'] = '/static/' + result['web_extracted_audio']
        if result.get('web_synthesized_audio'):
            result['web_synthesized_audio'] = '/static/' + result['web_synthesized_audio']
            
        result['web_original_video'] = None
        return jsonify(result)
        
    except Exception as e:
        print(f"Text translation error: {e}")
        return jsonify({'status': 'failed', 'error': str(e)}), 500

@app.route('/translate_audio', methods=['POST'])
def translate_audio():
    """
    Accepts browser microphone recorded audio file (.webm/ogg/wav),
    transcribes it, and runs the translation pipeline.
    """
    if 'audio' not in request.files:
        return jsonify({'status': 'failed', 'error': 'No audio file provided'}), 400
        
    file = request.files['audio']
    if file.filename == '':
        return jsonify({'status': 'failed', 'error': 'No audio file selected'}), 400
        
    target_lang = request.form.get('target_lang', 'te')
    
    try:
        # Save temporary uploaded browser audio file
        ext = os.path.splitext(file.filename)[1] or '.webm'
        temp_audio_name = f"mic_input{ext}"
        temp_audio_path = os.path.join(UPLOAD_FOLDER, temp_audio_name)
        file.save(temp_audio_path)
        
        # Convert webm/ogg/etc. to 16kHz WAV format (as expected by sr.AudioFile)
        wav_audio_name = "mic_input_converted.wav"
        wav_audio_path = os.path.join(UPLOAD_FOLDER, wav_audio_name)
        
        print(f"Converting browser recorded audio {temp_audio_path} to WAV...")
        from moviepy.editor import AudioFileClip
        clip = AudioFileClip(temp_audio_path)
        clip.write_audiofile(
            wav_audio_path,
            fps=16000,
            nbytes=2,
            codec='pcm_s16le',
            verbose=False,
            logger=None
        )
        clip.close()
        
        # Clean up temp upload file
        try:
            os.remove(temp_audio_path)
        except Exception:
            pass
            
        # Execute the pipeline with video_path=None and passing wav_audio_path
        result = run_translation_pipeline(
            video_path=None,
            output_dir=OUTPUT_FOLDER,
            web_static_dir=app.static_folder,
            target_lang=target_lang,
            audio_input_path=wav_audio_path
        )
        
        # Prepend '/static/' prefix for web routing compatibility
        if result.get('web_translated_video'):
            result['web_translated_video'] = '/static/' + result['web_translated_video']
        if result.get('web_extracted_audio'):
            result['web_extracted_audio'] = '/static/' + result['web_extracted_audio']
        if result.get('web_synthesized_audio'):
            result['web_synthesized_audio'] = '/static/' + result['web_synthesized_audio']
            
        result['web_original_video'] = None
        return jsonify(result)
        
    except Exception as e:
        print(f"Microphone audio translation error: {e}")
        return jsonify({'status': 'failed', 'error': str(e)}), 500

def generate_demo_video(target_path):
    """
    Generates a 7-second sample English MP4 video containing simple visual slides
    and a voice track synthesized using gTTS (lang='en').
    Script reads: 'Good morning everyone. I am reading a book. I eat a mango.'
    """
    from gtts import gTTS
    from moviepy.editor import ColorClip, AudioFileClip
    
    # 1. Synthesize speech audio in English
    temp_mp3 = os.path.join(UPLOAD_FOLDER, 'temp_demo_speech.mp3')
    speech_text = "Good morning everyone. I am reading a book. I eat a mango."
    tts = gTTS(text=speech_text, lang='en', slow=False)
    tts.save(temp_mp3)
    
    # 2. Open audio clip and get its duration
    audio_clip = AudioFileClip(temp_mp3)
    duration = audio_clip.duration
    
    # 3. Create a dark slate background ColorClip, syncing its duration to the audio
    video_clip = ColorClip(size=(640, 360), color=(15, 23, 42), duration=duration)
    video_clip = video_clip.set_audio(audio_clip)
    
    # 4. Export video to the target path
    video_clip.write_videofile(
        target_path,
        fps=24,
        codec='libx264',
        audio_codec='aac',
        verbose=False,
        logger=None
    )
    
    # 5. Clean resources
    audio_clip.close()
    video_clip.close()
    
    try:
        os.remove(temp_mp3)
    except Exception:
        pass
    print("Demo video generated successfully.")

if __name__ == '__main__':
    # Start web server on port 5000
    app.run(debug=True, port=5000)
