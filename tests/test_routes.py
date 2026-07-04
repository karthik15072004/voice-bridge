import io
import os
import sys
import unittest

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.modules['torch'] = None

from app import app

class TestVoiceBridgeRoutes(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_translate_text_route(self):
        """Test the text translation endpoint."""
        response = self.app.post('/translate_text', data={
            'text': 'Good morning everyone. I eat a mango.',
            'target_lang': 'hi'
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get('status'), 'success', msg=f"Text translation failed: {data.get('error')}")
        self.assertIn('सभी को सुप्रभात', data['full_telugu'])
        self.assertIn('आम', data['full_telugu'])
        print("[+] /translate_text route test passed successfully.")

    def test_translate_audio_route(self):
        """Test the audio translation endpoint by uploading a dummy audio clip."""
        uploads_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "uploads")
        os.makedirs(uploads_dir, exist_ok=True)
        dummy_mp3_path = os.path.join(uploads_dir, "dummy_test.mp3")
        
        # Write real MP3 audio using gTTS
        from gtts import gTTS
        tts = gTTS(text="Good morning everyone.", lang='en')
        tts.save(dummy_mp3_path)

        with open(dummy_mp3_path, 'rb') as audio_file:
            response = self.app.post('/translate_audio', data={
                'audio': (audio_file, 'dummy_test.mp3'),
                'target_lang': 'te'
            })
            
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get('status'), 'success', msg=f"Audio translation failed: {data.get('error')}")
        self.assertIn('అందరికీ శుభోదయం', data['full_telugu'])
        print("[+] /translate_audio route test passed successfully.")
        
        # Cleanup
        if os.path.exists(dummy_mp3_path):
            os.remove(dummy_mp3_path)

if __name__ == '__main__':
    unittest.main()
