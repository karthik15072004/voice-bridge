import os
from gtts import gTTS

def text_to_speech(text, output_audio_path, lang='te'):
    """
    Synthesizes Telugu text into an audio file.
    Uses gTTS for high-quality results. Falls back to pyttsx3 (offline) 
    or a silent WAV generator if both fail.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_audio_path)), exist_ok=True)
    
    # Check if target is wav or mp3
    is_wav = output_audio_path.endswith('.wav')
    temp_mp3 = output_audio_path.replace('.wav', '.mp3') if is_wav else output_audio_path
    
    try:
        lang_names = {'te': 'Telugu', 'hi': 'Hindi', 'ta': 'Tamil', 'ml': 'Malayalam'}
        lang_name = lang_names.get(lang, 'Telugu')
        print(f"Synthesizing {lang_name} speech: '{text}'...")
        
        # 1. Primary: gTTS
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(temp_mp3)
        
        # If WAV is requested, convert MP3 to WAV using MoviePy
        if is_wav:
            from moviepy.editor import AudioFileClip
            audio_clip = AudioFileClip(temp_mp3)
            audio_clip.write_audiofile(
                output_audio_path,
                fps=16000,
                nbytes=2,
                codec='pcm_s16le',
                verbose=False,
                logger=None
            )
            audio_clip.close()
            try:
                os.remove(temp_mp3)
            except Exception:
                pass
                
        print(f"Speech synthesis completed: {output_audio_path}")
        return output_audio_path
        
    except Exception as e:
        print(f"gTTS API failed: {e}. Falling back to pyttsx3 (offline).")
        
        # 2. Secondary Fallback: pyttsx3 offline TTS
        try:
            import pyttsx3
            engine = pyttsx3.init()
            
            # Search for a target voice id matching the language
            voices = engine.getProperty('voices')
            target_voice = None
            lang_patterns = {
                'te': ['telugu', 'te'],
                'hi': ['hindi', 'hi'],
                'ta': ['tamil', 'ta'],
                'ml': ['malayalam', 'ml']
            }
            patterns = lang_patterns.get(lang, ['telugu', 'te'])
            for voice in voices:
                if any(p in voice.name.lower() or p in getattr(voice, 'languages', []) for p in patterns):
                    target_voice = voice.id
                    break
            
            if target_voice:
                engine.setProperty('voice', target_voice)
            
            engine.save_to_file(text, output_audio_path)
            engine.runAndWait()
            print(f"Speech synthesized offline using pyttsx3 to {output_audio_path}")
            return output_audio_path
            
        except Exception as py_err:
            print(f"pyttsx3 failed: {py_err}. Creating a backup silent WAV file.")
            
            # 3. Tertiary Fallback: Generate a silent WAV file (prevents video merging crashes)
            import wave
            try:
                with wave.open(output_audio_path, 'wb') as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(16000)
                    # 1.5 seconds of silence (30000 bytes for 16kHz 16-bit mono)
                    wav_file.writeframes(b'\x00' * 48000)
                print(f"Created silent fallback audio at {output_audio_path}")
                return output_audio_path
            except Exception as wav_err:
                print(f"Failed to generate silent WAV: {wav_err}")
                raise wav_err
