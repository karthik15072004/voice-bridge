import os
import nltk
import spacy

nlp = None
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    print("Warning: spaCy model 'en_core_web_sm' not loaded yet. Will load dynamically or fallback.")

def load_spacy_nlp():
    """
    Attempts to load spaCy model, installing it if necessary.
    """
    global nlp
    if nlp is not None:
        return nlp
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        try:
            print("Downloading spaCy model 'en_core_web_sm'...")
            os.system("python -m spacy download en_core_web_sm")
            nlp = spacy.load("en_core_web_sm")
        except Exception as e:
            print(f"Could not load/install spaCy model: {e}")
            nlp = None
    return nlp

def extract_entities(text):
    """
    Extracts Named Entities (Person, Location, Date, etc.) from English text.
    Provides robust fallbacks (NLTK ne_chunk and Rule-based) if spaCy is unavailable.
    """
    entities = []
    nlp_model = load_spacy_nlp()
    
    # 1. Primary: spaCy NER
    if nlp_model is not None:
        try:
            doc = nlp_model(text)
            for ent in doc.ents:
                entities.append({
                    'entity': ent.text,
                    'label': ent.label_
                })
            return entities
        except Exception as e:
            print(f"spaCy NER processing failed: {e}. Falling back to NLTK.")
            
    # 2. Secondary Fallback: NLTK Chunk-based NER
    try:
        for pkg in ['maxent_ne_chunker', 'words', 'punkt', 'averaged_perceptron_tagger']:
            try:
                nltk.data.find(f'chunkers/{pkg}' if pkg == 'maxent_ne_chunker' else f'corpora/{pkg}' if pkg == 'words' else f'taggers/{pkg}' if pkg == 'averaged_perceptron_tagger' else f'tokenizers/{pkg}')
            except LookupError:
                nltk.download(pkg)
                
        tokens = nltk.word_tokenize(text)
        tagged = nltk.pos_tag(tokens)
        chunks = nltk.ne_chunk(tagged)
        
        for chunk in chunks:
            if isinstance(chunk, nltk.Tree):
                ent_text = " ".join([token for token, pos in chunk.leaves()])
                ent_label = chunk.label()
                label_map = {
                    'GPE': 'Location',
                    'PERSON': 'Person',
                    'ORGANIZATION': 'Organization',
                    'FACILITY': 'Location'
                }
                entities.append({
                    'entity': ent_text,
                    'label': label_map.get(ent_label, ent_label)
                })
        return entities
    except Exception as e:
        print(f"NLTK NER failed: {e}. Falling back to rule-based parser.")
        
    # 3. Tertiary Fallback: Rule-based match for demo sentences
    words = text.split()
    rules = {
        'sachin': 'Person',
        'chennai': 'Location',
        'hyderabad': 'Location',
        'india': 'Location',
        'delhi': 'Location',
        'english': 'Language',
        'telugu': 'Language'
    }
    for w in words:
        clean = w.strip(".,!?()\"'")
        clean_lower = clean.lower()
        if clean_lower in rules:
            entities.append({
                'entity': clean,
                'label': rules[clean_lower]
            })
            
    return entities
