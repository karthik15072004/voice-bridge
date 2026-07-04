import os
import sys
import unittest

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.modules['torch'] = None

from pipeline import run_translation_pipeline
from pipeline.preprocessor import clean_and_tokenize, segment_sentences
from pipeline.pos_tagger import tag_sentence
from pipeline.translator import reorder_prepositional_phrases

class TestVoiceBridgePipeline(unittest.TestCase):
    def test_preprocessor(self):
        """Test tokenization and sentence clause splitting."""
        tokens = clean_and_tokenize("Hello! Welcome to my channel.")
        self.assertEqual(tokens, ["Hello", "Welcome", "to", "my", "channel"])
        
        segments = segment_sentences("hi welcome to my YouTube channel this is Vignesh Mitul")
        self.assertEqual(segments[0], "hi")
        self.assertEqual(segments[1], "welcome to my YouTube channel")
        self.assertEqual(segments[2], "this is Vignesh Mitul")
        print("[+] Preprocessor unit test passed.")

    def test_preposition_reordering(self):
        """Test preposition postposition conversion reordering."""
        tagged = [
            {"word": "to", "simplified_tag": "Preposition"},
            {"word": "my", "simplified_tag": "Pronoun"},
            {"word": "channel", "simplified_tag": "Noun"}
        ]
        reordered = reorder_prepositional_phrases(tagged)
        self.assertEqual([w["word"] for w in reordered], ["my", "channel", "to"])
        print("[+] Preposition reordering unit test passed.")

    def test_pipeline_e2e(self):
        """Test end-to-end translation pipeline for Hindi/Telugu/Tamil/Malayalam."""
        output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "output")
        
        # Test Hindi text translation
        result_hi = run_translation_pipeline(
            video_path=None,
            output_dir=output_dir,
            target_lang="hi",
            text_input="Good morning everyone."
        )
        self.assertEqual(result_hi["status"], "success")
        self.assertIn("सभी को सुप्रभात", result_hi["full_telugu"])
        
        # Test Telugu text translation
        result_te = run_translation_pipeline(
            video_path=None,
            output_dir=output_dir,
            target_lang="te",
            text_input="I eat a mango."
        )
        self.assertEqual(result_te["status"], "success")
        self.assertIn("నేను ఒక మామిడికాయ తింటాను", result_te["full_telugu"])
        print("[+] Pipeline E2E translation unit test passed.")

if __name__ == '__main__':
    unittest.main()
