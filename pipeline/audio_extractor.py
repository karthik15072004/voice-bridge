import os
from moviepy.editor import VideoFileClip

def extract_audio(video_path, output_audio_path):
    """
    Extracts audio from video_path and saves it as a WAV file.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found at {video_path}")
    
    # Ensure target directory exists
    os.makedirs(os.path.dirname(os.path.abspath(output_audio_path)), exist_ok=True)
    
    print(f"Extracting audio from {video_path}...")
    clip = VideoFileClip(video_path)
    if clip.audio is None:
        clip.close()
        raise ValueError("Video has no audio track!")
        
    # Write audio file (WAV PCM 16-bit mono/stereo)
    clip.audio.write_audiofile(
        output_audio_path,
        fps=16000,
        nbytes=2,
        codec='pcm_s16le',
        verbose=False,
        logger=None
    )
    clip.close()
    print(f"Audio successfully saved to {output_audio_path}")
    return output_audio_path
