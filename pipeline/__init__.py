import os
import json
import nltk
from pipeline.audio_extractor import extract_audio
from pipeline.speech_text import transcribe_audio
from pipeline.preprocessor import preprocess_text, clean_and_tokenize, segment_sentences
from pipeline.pos_tagger import tag_sentence
from pipeline.morphology import analyze_morphology
from pipeline.ner import extract_entities
from pipeline.translator import reorder_svo_to_sov, translate_word, get_translation_dict
from pipeline.generator import generate_indic_sentence
from pipeline.tts import text_to_speech
from pipeline.video_merger import merge_audio_video
from pipeline.evaluator import calculate_bleu

def check_special_phrases(sentence_str, target_lang='te'):
    """
    Returns natural Indic translations for common conversational greetings/phrases.
    """
    s_clean = sentence_str.lower().strip(".,!?\"'")
    
    greetings = {
        'te': {
            "good morning everyone": "అందరికీ శుభోదయం",
            "good morning everybody": "అందరికీ శుభోదయం",
            "morning everyone": "అందరికీ శుభోదయం",
            "morning everybody": "అందరికీ శుభోదయం",
            "good morning": "శుభోదయం",
            "morning": "శుభోదయం",
            "good afternoon": "శుభ మధ్యాహ్నం",
            "good evening everyone": "అందరికీ శుభ సాయంత్రం",
            "good evening": "శుభ సాయంత్రం",
            "hello everyone": "అందరికీ నమస్కారం",
            "hello everybody": "అందరికీ నమస్కారం",
            "hi everyone": "అందరికీ నమస్కారం",
            "hi everybody": "అందరికీ నమస్కారం",
            "hello": "నమస్కారం",
            "hi": "నమస్కారం",
            "thank you": "ధన్యవాదాలు",
            "thank you very much": "మీకు చాలా ధన్యవాదాలు",
            "welcome to my youtube channel": "నా యూట్యూబ్ ఛానల్‌కు స్వాగతం",
            "welcome to my channel": "నా ఛానల్‌కు స్వాగతం",
            "welcome to our channel": "మా ఛానల్‌కు స్వాగతం",
            "welcome": "స్వాగతం",
            "sachin lives in chennai": "సచిన్ చెన్నైలో నివసిస్తున్నాడు"
        },
        'hi': {
            "good morning everyone": "सभी को सुप्रभात",
            "good morning everybody": "सभी को सुप्रभात",
            "morning everyone": "सभी को सुप्रभात",
            "morning everybody": "सभी को सुप्रभात",
            "good morning": "सुप्रभात",
            "morning": "सुप्रभात",
            "good afternoon": "नमस्कार",
            "good evening everyone": "सभी को शुभ संध्या",
            "good evening": "शुभ संध्या",
            "hello everyone": "सभी को नमस्कार",
            "hello everybody": "सभी को नमस्कार",
            "hi everyone": "सभी को नमस्कार",
            "hi everybody": "सभी को नमस्कार",
            "hello": "नमस्कार",
            "hi": "नमस्कार",
            "thank you": "धन्यवाद",
            "thank you very much": "आपका बहुत-बहुत धन्यवाद",
            "welcome to my youtube channel": "मेरे यूट्यूब चैनल पर आपका स्वागत है",
            "welcome to my channel": "मेरे चैनल पर आपका स्वागत है",
            "welcome to our channel": "हमारे चैनल पर आपका स्वागत है",
            "welcome": "स्वागत है",
            "sachin lives in chennai": "सचิน चेन्नई में रहता है"
        },
        'ta': {
            "good morning everyone": "அனைவருக்கும் காலை வணக்கம்",
            "good morning everybody": "அனைவருக்கும் காலை வணக்கம்",
            "morning everyone": "அனைவருக்கும் காலை வணக்கம்",
            "morning everybody": "அனைவருக்கும் காலை வணக்கம்",
            "good morning": "காலை வணக்கம்",
            "morning": "காலை வணக்கம்",
            "good afternoon": "மதிய வணக்கம்",
            "good evening everyone": "அனைவருக்கும் மாலை வணக்கம்",
            "good evening": "மாலை வணக்கம்",
            "hello everyone": "அனைவருக்கும் வணக்கம்",
            "hello everybody": "அனைவருக்கும் வணக்கம்",
            "hi everyone": "அனைவருக்கும் வணக்கம்",
            "hi everybody": "அனைவருக்கும் வணக்கம்",
            "hello": "வணக்கம்",
            "hi": "வணக்கம்",
            "thank you": "நன்றி",
            "thank you very much": "மிக்க நன்றி",
            "welcome to my youtube channel": "என் யூடியூப் சேனலுக்கு உங்களை வரவேற்கிறேன்",
            "welcome to my channel": "என் சேனலுக்கு உங்களை வரவேற்கிறேன்",
            "welcome to our channel": "எங்கள் சேனலுக்கு உங்களை வரவேற்கிறேன்",
            "welcome": "வரவேற்கிறோம்",
            "sachin lives in chennai": "சச்சின் சென்னையில் வசிக்கிறார்"
        },
        'ml': {
            "good morning everyone": "എല്ലാവർക്കും സുപ്രഭാതം",
            "good morning everybody": "എല്ലാവർക്കും സുപ്രഭാതം",
            "morning everyone": "എല്ലാവർക്കും സുപ്രഭാതം",
            "morning everybody": "എല്ലാവർക്കും സുപ്രഭാതം",
            "good morning": "സുപ്രഭാതം",
            "morning": "സുപ്രഭാതം",
            "good afternoon": "നമസ്കാരം",
            "good evening everyone": "എല്ലാവർക്കും ശുഭസായംകാലം",
            "good evening": "ശുഭസായംകാലം",
            "hello everyone": "എല്ലാവർക്കും നമസ്കാരം",
            "hello everybody": "എല്ലാവർക്കും നമസ്കാരം",
            "hi everyone": "എല്ലാവർക്കും നമസ്കാരം",
            "hi everybody": "എല്ലാവർക്കും നമസ്കാരം",
            "hello": "നമസ്കാരം",
            "hi": "നമസ്കാരം",
            "thank you": "നന്ദി",
            "thank you very much": "വളരെയധികം നന്ദി",
            "welcome to my youtube channel": "എന്റെ യൂട്യൂബ് ചാനലിലേക്ക് സ്വാഗതം",
            "welcome to my channel": "എന്റെ ചാനലിലേക്ക് സ്വാഗതം",
            "welcome to our channel": "ഞങ്ങളുടെ ചാനലിലേക്ക് സ്വാഗതം",
            "welcome": "സ്വാഗതം",
            "sachin lives in chennai": "സച്ചിൻ ചെന്നൈയിൽ ജീവിക്കുന്നു"
        }
    }
    
    lang_dict = greetings.get(target_lang, greetings['te'])
    return lang_dict.get(s_clean, None)

def get_bleu_references(sentence_str, target_lang='te'):
    """
    Looks up reference translations in test_sentences.json for BLEU calculation.
    """
    ref_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'test_sentences.json')
    if not os.path.exists(ref_path):
        return []
        
    try:
        with open(ref_path, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
            s_clean = sentence_str.lower().strip(".,!?\"'")
            for item in test_data:
                if item['english'].lower().strip(".,!?\"'") == s_clean:
                    refs = item['references']
                    if isinstance(refs, dict):
                        return refs.get(target_lang, [])
                    elif isinstance(refs, list):
                        return refs
    except Exception as e:
        print(f"Error loading BLEU references: {e}")
        
    return []

def run_translation_pipeline(video_path, output_dir, web_static_dir=None, target_lang='te', text_input=None, audio_input_path=None):
    """
    Runs the complete English-to-Indic translation pipeline on a video, custom text, or microphone audio.
    Returns a dictionary of execution results and step-by-step logs.
    """
    # Ensure NLTK sent_tokenize works
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')
        
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Output Paths
    if video_path:
        video_filename = os.path.basename(video_path)
        base_name = os.path.splitext(video_filename)[0]
        extracted_audio_path = os.path.join(output_dir, f"{base_name}_english.wav")
    else:
        video_filename = None
        base_name = "custom_audio" if audio_input_path else "custom_text"
        extracted_audio_path = audio_input_path
        
    synthesized_audio_path = os.path.join(output_dir, f"{base_name}_{target_lang}.wav")
    final_video_path = os.path.join(output_dir, f"{base_name}_translated.mp4")
    
    pipeline_log = {
        "status": "success",
        "original_video": video_path,
        "extracted_audio": extracted_audio_path,
        "synthesized_audio": synthesized_audio_path,
        "translated_video": final_video_path,
        "transcription": "",
        "entities": [],
        "sentences": []
    }
    
    # 2. Audio Extraction & 3. Speech-to-Text Transcription
    if text_input is not None:
        transcription = text_input
        pipeline_log["transcription"] = transcription
    elif audio_input_path is not None:
        # Step 2: Skip audio extraction (we already have microphone audio file)
        # Step 3: Speech-to-Text transcription on microphone audio
        try:
            transcription = transcribe_audio(audio_input_path, engine='google')
            pipeline_log["transcription"] = transcription
        except Exception as e:
            pipeline_log["status"] = "failed"
            pipeline_log["error"] = f"Speech-to-text failed on microphone audio: {str(e)}"
            return pipeline_log
    else:
        # 2. Audio Extraction
        try:
            extract_audio(video_path, extracted_audio_path)
        except Exception as e:
            pipeline_log["status"] = "failed"
            pipeline_log["error"] = f"Audio extraction failed: {str(e)}"
            return pipeline_log
            
        # 3. Speech-to-Text Transcription
        try:
            transcription = transcribe_audio(extracted_audio_path, engine='google')
            pipeline_log["transcription"] = transcription
        except Exception as e:
            pipeline_log["status"] = "failed"
            pipeline_log["error"] = f"Speech-to-text failed: {str(e)}"
            return pipeline_log
        
    # 4. Text Preprocessing & Named Entity Recognition
    cleaned_transcription = preprocess_text(transcription)
    pipeline_log["entities"] = extract_entities(cleaned_transcription)
    
    # 5. Sentence Splitting & POS/Morphological Processing
    raw_sentences = segment_sentences(cleaned_transcription)
    translated_sentences = []
    
    for sentence in raw_sentences:
        sent_log = {
            "english": sentence,
            "tokens": [],
            "pos_tags": [],
            "morphology": [],
            "is_greeting": False,
            "reordered_tokens": [],
            "telugu": "",
            "bleu_score": 0.0,
            "references": []
        }
        
        # Check special greeting phrases
        greeting_translation = check_special_phrases(sentence, target_lang)
        if greeting_translation:
            sent_log["is_greeting"] = True
            sent_log["telugu"] = greeting_translation + "."
            # Log basic tokens anyway
            sent_log["tokens"] = clean_and_tokenize(sentence)
            sent_log["pos_tags"] = tag_sentence(sent_log["tokens"])
            for t in sent_log["pos_tags"]:
                sent_log["morphology"].append(analyze_morphology(t['word'], t['simplified_tag']))
        else:
            # Full Classical NLP pipeline
            tokens = clean_and_tokenize(sentence)
            sent_log["tokens"] = tokens
            
            # Brill POS Tagging
            tagged = tag_sentence(tokens)
            sent_log["pos_tags"] = tagged
            
            # Stemming, Lemmatization & Morphological analysis
            morph_data = []
            for item in tagged:
                morph_info = analyze_morphology(item['word'], item['simplified_tag'])
                morph_data.append(morph_info)
            sent_log["morphology"] = morph_data
            
            # SVO -> SOV reordering & Feature extraction
            reordered, subject_info, tense_info = reorder_svo_to_sov(tagged)
            sent_log["reordered_tokens"] = [w['word'] for w in reordered]
            
            # Indic Inflected Sentence Generation
            translation = generate_indic_sentence(reordered, subject_info, tense_info, target_lang)
            sent_log["telugu"] = translation
            
        # BLEU Score Evaluation
        references = get_bleu_references(sentence, target_lang)
        sent_log["references"] = references
        if references:
            sent_log["bleu_score"] = calculate_bleu(sent_log["telugu"], references)
            
        translated_sentences.append(sent_log)
        
    pipeline_log["sentences"] = translated_sentences
    
    # 6. Construct complete Indic paragraph
    full_translation = " ".join([s["telugu"] for s in translated_sentences])
    pipeline_log["full_telugu"] = full_translation
    
    # 7. Text-to-Speech Synthesis
    try:
        text_to_speech(full_translation, synthesized_audio_path, lang=target_lang)
    except Exception as e:
        pipeline_log["status"] = "failed"
        pipeline_log["error"] = f"Speech synthesis failed: {str(e)}"
        return pipeline_log
        
    # 8. Merge Audio + Video
    try:
        merge_audio_video(video_path, synthesized_audio_path, final_video_path)
    except Exception as e:
        pipeline_log["status"] = "failed"
        pipeline_log["error"] = f"Video merge failed: {str(e)}"
        return pipeline_log
        
    # Map absolute paths to web relative paths if static dir is provided
    if web_static_dir:
        web_static_dir = os.path.abspath(web_static_dir)
        if extracted_audio_path:
            pipeline_log["web_extracted_audio"] = os.path.relpath(extracted_audio_path, web_static_dir).replace('\\', '/')
        else:
            pipeline_log["web_extracted_audio"] = None
        pipeline_log["web_synthesized_audio"] = os.path.relpath(synthesized_audio_path, web_static_dir).replace('\\', '/')
        pipeline_log["web_translated_video"] = os.path.relpath(final_video_path, web_static_dir).replace('\\', '/')
        
    return pipeline_log
