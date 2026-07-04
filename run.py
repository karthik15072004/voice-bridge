import os
import sys

# Reconfigure stdout/stderr to support UTF-8 on Windows console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Prevent importing broken torch installation on host system
sys.modules['torch'] = None

# Add current folder to system paths
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def setup_resources():
    """
    Downloads NLTK and spaCy models and warms up the Brill POS Tagger.
    """
    print("\n==========================================")
    print("      Voice Bridge AI: Resource Setup     ")
    print("==========================================\n")
    
    # 1. Download NLTK resources
    import nltk
    nltk_packages = ['punkt', 'averaged_perceptron_tagger', 'wordnet', 'omw-1.4', 'brown', 'maxent_ne_chunker', 'words']
    print("Checking NLTK datasets:")
    for pkg in nltk_packages:
        try:
            if pkg == 'brown':
                nltk.data.find('corpora/brown')
            elif pkg == 'wordnet':
                nltk.data.find('corpora/wordnet')
            elif pkg == 'omw-1.4':
                nltk.data.find('corpora/omw-1.4')
            elif pkg == 'maxent_ne_chunker':
                nltk.data.find('chunkers/maxent_ne_chunker')
            elif pkg == 'words':
                nltk.data.find('corpora/words')
            elif pkg == 'averaged_perceptron_tagger':
                nltk.data.find('taggers/averaged_perceptron_tagger')
            elif pkg == 'punkt':
                nltk.data.find('tokenizers/punkt')
            else:
                nltk.data.find(pkg)
            print(f"  [+] NLTK '{pkg}': OK")
        except LookupError:
            print(f"  [-] NLTK '{pkg}': downloading...")
            nltk.download(pkg)
            
    # 2. Download spaCy models
    import spacy
    print("\nChecking spaCy model 'en_core_web_sm':")
    try:
        spacy.load("en_core_web_sm")
        print("  [+] spaCy 'en_core_web_sm': OK")
    except Exception:
        print("  [-] spaCy 'en_core_web_sm': downloading...")
        os.system("python -m spacy download en_core_web_sm")
        
    # 3. Train the Brill POS Tagger
    print("\nChecking Brill POS Tagger cache:")
    from pipeline.pos_tagger import load_or_train_tagger
    load_or_train_tagger()
    print("  [+] Brill Tagger: Ready")
    
    print("\n==========================================")
    print("          Setup Complete & Ready          ")
    print("==========================================\n")

if __name__ == '__main__':
    # Verify imports
    try:
        import flask
        import gtts
        import moviepy
        import speech_recognition
    except ImportError as e:
        print(f"Error: Required library is not installed: {e}")
        print("Please wait for pip installation to finish or run 'pip install -r requirements.txt'.")
        sys.exit(1)
        
    # Run setup
    setup_resources()
    
    # Launch server
    from app import app
    print("Starting Voice Bridge AI server at http://127.0.0.1:5000 ...")
    app.run(debug=True, host='127.0.0.1', port=5000)
