import os
import sys

# Reconfigure stdout/stderr to support UTF-8 on Windows console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Prevent importing broken torch installation on host system
sys.modules['torch'] = None

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_pipeline():
    """
    Automated test script to run translation pipeline end-to-end and log metrics.
    """
    print("\n==========================================")
    print("      Voice Bridge AI: Verification       ")
    print("==========================================\n")
    
    # 1. Warmup libraries and resources
    try:
        from run import setup_resources
        setup_resources()
    except Exception as e:
        print(f"Error: Setup failed: {e}")
        return False
        
    # Create test directories
    uploads_dir = "static/uploads"
    output_dir = "static/output"
    os.makedirs(uploads_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    test_video = os.path.join(uploads_dir, "test_verify.mp4")
    
    # 2. Generate a sample English video if not exists
    if not os.path.exists(test_video):
        print("Generating mock video for verification...")
        try:
            from app import generate_demo_video
            generate_demo_video(test_video)
            print("  [+] Test video generated successfully.")
        except Exception as e:
            print(f"  [-] Failed to generate test video: {e}")
            return False
            
    # 3. Run Pipeline for all target languages
    from pipeline import run_translation_pipeline
    languages = ['te', 'hi', 'ta', 'ml']
    lang_names = {'te': 'Telugu', 'hi': 'Hindi', 'ta': 'Tamil', 'ml': 'Malayalam'}
    all_passed = True
    
    for lang in languages:
        name = lang_names[lang]
        print(f"\n------------------------------------------")
        print(f"  Testing Target Language: {name} ({lang.upper()})")
        print(f"------------------------------------------")
        
        try:
            print(f"Executing translation pipeline for {name}...")
            result = run_translation_pipeline(test_video, output_dir, target_lang=lang)
            
            # Verify output status
            if result.get("status") == "success":
                print(f"  [+] Pipeline execution: SUCCESS")
                print(f"  [+] Original Text:      '{result.get('transcription')}'")
                print(f"  [+] {name} Output:      '{result.get('full_telugu')}'")
                
                # Verify intermediate output files
                files_to_check = [
                    result.get("extracted_audio"),
                    result.get("synthesized_audio"),
                    result.get("translated_video")
                ]
                
                print("\nVerifying output files:")
                for f in files_to_check:
                    if f and os.path.exists(f):
                        print(f"  [+] File exists: {f} (Size: {os.path.getsize(f)} bytes)")
                    else:
                        print(f"  [-] File missing or invalid: {f}")
                        all_passed = False
                        
                # Verify sentence stats & BLEU
                print("\nVerifying NLP stages for each sentence:")
                for idx, sent in enumerate(result.get("sentences", [])):
                    print(f"  Sentence {idx+1}: '{sent['english']}'")
                    print(f"    - Tokens: {sent['tokens']}")
                    print(f"    - POS Tags: {[ (t['word'], t['simplified_tag']) for t in sent['pos_tags'] ]}")
                    print(f"    - Morph: {[ (m['word'], m['lemma'], m['feature']) for m in sent['morphology'] ]}")
                    print(f"    - Reordered: {sent['reordered_tokens']}")
                    print(f"    - {name} Translation: '{sent['telugu']}'")
                    print(f"    - BLEU Score: {sent['bleu_score']}%")
            else:
                print(f"  [-] Pipeline execution: FAILED. Error: {result.get('error')}")
                all_passed = False
                
        except Exception as e:
            print(f"[-] Pipeline crashed for {name}: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
            
    if all_passed:
        print("\n==========================================")
        print("    All Language Verifications: PASS      ")
        print("==========================================\n")
        return True
    else:
        print("\n==========================================")
        print("    Language Verification Check: FAIL      ")
        print("==========================================\n")
        return False

if __name__ == '__main__':
    success = test_pipeline()
    sys.exit(0 if success else 1)
