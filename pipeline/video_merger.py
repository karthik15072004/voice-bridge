import os
from moviepy.editor import VideoFileClip, AudioFileClip

def merge_audio_video(video_path, audio_path, output_video_path):
    """
    Merges the video from video_path and the audio from audio_path.
    If video_path is None, generates a premium dark theme background slide.
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found at {audio_path}")
        
    os.makedirs(os.path.dirname(os.path.abspath(output_video_path)), exist_ok=True)
    audio_clip = AudioFileClip(audio_path)
    
    if video_path is None:
        from moviepy.editor import ColorClip
        print(f"No source video provided. Generating dark theme background clip matching audio ({audio_path})...")
        video_clip = ColorClip(size=(640, 360), color=(15, 23, 42), duration=audio_clip.duration)
    else:
        if not os.path.exists(video_path):
            audio_clip.close()
            raise FileNotFoundError(f"Video file not found at {video_path}")
        print(f"Merging video ({video_path}) and audio ({audio_path})...")
        video_clip = VideoFileClip(video_path)
        
    # Set the video clip's audio to the new audio
    video_with_new_audio = video_clip.set_audio(audio_clip)
    
    # Write the result to a file (MP4 format with web-compatible codecs)
    temp_audio_file = os.path.join(os.path.dirname(output_video_path), 'temp_merge_audio.m4a')
    
    fps = video_clip.fps if (hasattr(video_clip, 'fps') and video_clip.fps) else 24
    
    video_with_new_audio.write_videofile(
        output_video_path,
        fps=fps,
        codec='libx264',
        audio_codec='aac',
        audio_fps=44100,  # Resample to 44.1kHz for browser compatibility
        temp_audiofile=temp_audio_file,
        remove_temp=True,
        verbose=False,
        logger=None
    )
    
    # Clean up resources
    audio_clip.close()
    video_clip.close()
    video_with_new_audio.close()
    
    print(f"Merged video exported successfully to {output_video_path}")
    return output_video_path
