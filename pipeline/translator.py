import csv
import os
import nltk
from pipeline.pos_tagger import tag_sentence
from pipeline.morphology import analyze_morphology

DICTIONARY_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'dictionary.csv')

_dict_cache = None

def load_dictionary():
    """
    Loads English-to-Indic translation dictionary from CSV.
    """
    dictionary = {}
    if not os.path.exists(DICTIONARY_PATH):
        print(f"Error: Dictionary not found at {DICTIONARY_PATH}")
        return dictionary
        
    with open(DICTIONARY_PATH, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            eng = row['english'].strip().lower()
            cat = row['pos_category'].strip()
            dictionary[eng] = {
                'telugu': row.get('telugu', '').strip(),
                'hindi': row.get('hindi', '').strip(),
                'tamil': row.get('tamil', '').strip(),
                'malayalam': row.get('malayalam', '').strip(),
                'pos_category': cat
            }
    return dictionary

def get_translation_dict():
    """
    Returns the cached dictionary.
    """
    global _dict_cache
    if _dict_cache is None:
        _dict_cache = load_dictionary()
    return _dict_cache

def translate_word(word, pos_category, target_lang='te'):
    """
    Translates a single word based on POS category and target language.
    Uses lemma fallback if direct lookup fails.
    """
    d = get_translation_dict()
    w_lower = word.lower()
    
    # Map language code to dictionary columns
    lang_map = {
        'te': 'telugu',
        'hi': 'hindi',
        'ta': 'tamil',
        'ml': 'malayalam'
    }
    lang_key = lang_map.get(target_lang, 'telugu')
    
    # 1. Direct translation
    if w_lower in d and d[w_lower].get(lang_key):
        return d[w_lower][lang_key]
        
    # 2. Lemma translation fallback
    from pipeline.morphology import get_lemma
    lemma = get_lemma(w_lower, pos_category)
    if lemma in d and d[lemma].get(lang_key):
        return d[lemma][lang_key]
        
    # 3. Numeric values fallback
    if w_lower.isdigit():
        return w_lower
        
    return word

def reorder_prepositional_phrases(tagged_words):
    """
    Finds prepositions in a sentence and moves them to the end of the noun phrase 
    that immediately follows them (e.g. 'to my channel' -> 'my channel to').
    Also handles noun modifiers: 'Noun1 + Prep + NounPhrase2' -> 'NounPhrase2 + Prep + Noun1'
    (e.g. 'book on Natural Language Processing' -> 'Natural Language Processing on book').
    """
    result = []
    i = 0
    n = len(tagged_words)
    while i < n:
        if i + 1 < n and tagged_words[i]['simplified_tag'] == 'Noun' and tagged_words[i+1]['simplified_tag'] == 'Preposition':
            noun1 = tagged_words[i]
            prep = tagged_words[i+1]
            np2 = []
            j = i + 2
            while j < n:
                next_tag = tagged_words[j]['simplified_tag']
                if next_tag in ('Noun', 'Pronoun', 'Adjective', 'Article', 'Other'):
                    np2.append(tagged_words[j])
                    j += 1
                else:
                    break
            if np2:
                # Group the entire noun phrase preceding the preposition
                np1 = [noun1]
                while result:
                    last_tag = result[-1]['simplified_tag']
                    if last_tag in ('Adjective', 'Article', 'Noun', 'Other'):
                        np1.insert(0, result.pop())
                    else:
                        break
                result.extend(np2)
                result.append(prep)
                result.extend(np1)
                i = j
            else:
                result.append(noun1)
                result.append(prep)
                i += 2
        elif tagged_words[i]['simplified_tag'] == 'Preposition':
            prep = tagged_words[i]
            np = []
            j = i + 1
            while j < n:
                next_tag = tagged_words[j]['simplified_tag']
                if next_tag in ('Noun', 'Pronoun', 'Adjective', 'Article', 'Other'):
                    np.append(tagged_words[j])
                    j += 1
                else:
                    break
            if np:
                result.extend(np)
                result.append(prep)
                i = j
            else:
                result.append(prep)
                i += 1
        else:
            result.append(tagged_words[i])
            i += 1
    return result

def reorder_svo_to_sov(tagged_words):
    """
    Detects Subject (S), Object (O), and Verb (V) inside a tagged sentence 
    and returns them in SOV order, along with subject agreement features 
    and verb tenses.
    First applies prepositional phrase reordering (moving prepositions to the end of noun phrases).
    """
    # 1. Reorder prepositional phrases first
    tagged_words = reorder_prepositional_phrases(tagged_words)
    
    verb_indices = []
    for i, w in enumerate(tagged_words):
        if w['simplified_tag'] == 'Verb':
            verb_indices.append(i)
            
    # Default subject/tense features
    subject_info = {
        'person': '3rd',
        'number': 'singular',
        'gender': 'neuter',
        'pronoun': None
    }
    tense_info = 'Present'
    
    if not verb_indices:
        # Greeting or fragment, no reordering needed
        return tagged_words, subject_info, tense_info
        
    first_verb_idx = verb_indices[0]
    
    # Subject: words before the first verb
    subject = tagged_words[:first_verb_idx]
    
    # Verbs: only the words tagged as Verb
    verbs = [w for w in tagged_words if w['simplified_tag'] == 'Verb']
    
    # Object: words after first verb that are NOT verbs
    obj = [w for w in tagged_words[first_verb_idx:] if w['simplified_tag'] != 'Verb']
    
    # Extract subject morphology features for subject-verb agreement in Telugu
    for w in subject:
        w_lower = w['word'].lower()
        if w['simplified_tag'] == 'Pronoun':
            subject_info['pronoun'] = w_lower
            if w_lower in ('i', 'me'):
                subject_info['person'] = '1st'
                subject_info['number'] = 'singular'
                subject_info['gender'] = 'any'
            elif w_lower in ('we', 'us'):
                subject_info['person'] = '1st'
                subject_info['number'] = 'plural'
                subject_info['gender'] = 'any'
            elif w_lower in ('you'):
                subject_info['person'] = '2nd'
                subject_info['number'] = 'singular'
                subject_info['gender'] = 'any'
            elif w_lower in ('he', 'him'):
                subject_info['person'] = '3rd'
                subject_info['number'] = 'singular'
                subject_info['gender'] = 'masculine'
            elif w_lower in ('she', 'her'):
                subject_info['person'] = '3rd'
                subject_info['number'] = 'singular'
                subject_info['gender'] = 'feminine'
            elif w_lower in ('they', 'them'):
                subject_info['person'] = '3rd'
                subject_info['number'] = 'plural'
                subject_info['gender'] = 'any'
            elif w_lower in ('it'):
                subject_info['person'] = '3rd'
                subject_info['number'] = 'singular'
                subject_info['gender'] = 'neuter'
        elif w['simplified_tag'] == 'Noun':
            subject_info['person'] = '3rd'
            morph = analyze_morphology(w['word'], 'Noun')
            if morph['feature'] == 'Plural':
                subject_info['number'] = 'plural'
            else:
                subject_info['number'] = 'singular'
            # Basic heuristic for common names
            if w_lower in ('sachin', 'rama', 'krishna'):
                subject_info['gender'] = 'masculine'
            elif w_lower in ('sita', 'mary', 'radha'):
                subject_info['gender'] = 'feminine'
            else:
                subject_info['gender'] = 'neuter'

    # Extract tense aspect from verb phrase
    main_verb = None
    for w in reversed(verbs):
        if w['word'].lower() not in ('am', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'do', 'does', 'did', 'been') or len(verbs) == 1:
            main_verb = w
            break
            
    if main_verb:
        morph = analyze_morphology(main_verb['word'], 'Verb')
        if morph['feature'] == 'Continuous':
            tense_info = 'Continuous'
        elif morph['feature'] == 'Past':
            tense_info = 'Past'
        elif morph['feature'] == '3rdPersonPresentSingular':
            tense_info = 'Present'
        else:
            aux_words = [v['word'].lower() for v in verbs if v != main_verb]
            if any(aux in aux_words for aux in ('was', 'were')):
                tense_info = 'PastContinuous'
            elif any(aux in aux_words for aux in ('will', 'shall', 'would')):
                tense_info = 'Future'
            else:
                tense_info = 'Present'
                
    # SVO -> SOV reordering
    reordered_words = subject + obj + verbs
    return reordered_words, subject_info, tense_info
