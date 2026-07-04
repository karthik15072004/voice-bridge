import os
import nltk
from nltk.stem import PorterStemmer, WordNetLemmatizer

# Ensure WordNet and OMW datasets are available
for pkg in ['wordnet', 'omw-1.4']:
    try:
        nltk.data.find(f'corpora/{pkg}')
    except LookupError:
        nltk.download(pkg)

stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()

def get_stem(word):
    """
    Returns the Porter Stem of a word.
    """
    return stemmer.stem(word)

def get_lemma(word, pos_category):
    """
    Returns the WordNet Lemma of a word, mapping custom POS tags to WordNet tags.
    """
    wn_pos = 'n'
    pos_lower = pos_category.lower()
    if pos_lower == 'verb':
        wn_pos = 'v'
    elif pos_lower == 'adjective':
        wn_pos = 'a'
    elif pos_lower == 'adverb':
        wn_pos = 'r'
        
    return lemmatizer.lemmatize(word, pos=wn_pos)

def analyze_morphology(word, pos_category):
    """
    Performs morphological analysis on a word.
    Deconstructs into prefix + root + suffix and identifies grammatical features.
    """
    word_lower = word.lower()
    
    stem = get_stem(word_lower)
    lemma = get_lemma(word_lower, pos_category)
    
    detected_prefix = ""
    detected_suffix = ""
    root = word_lower
    
    # Try using bilingual dictionary and lemma to extract morphological parts
    from pipeline.translator import get_translation_dict
    dictionary = get_translation_dict()
    
    if lemma in dictionary:
        # Lemma is a known root word!
        root = lemma
        if word_lower.startswith(lemma) and word_lower != lemma:
            # Suffix present (e.g. reading -> read + ing)
            detected_suffix = word_lower[len(lemma):]
        elif word_lower.endswith(lemma) and word_lower != lemma:
            # Prefix present (e.g. unread -> un + read)
            detected_prefix = word_lower[:-len(lemma)]
        elif word_lower != lemma:
            # Spelling changes (e.g. studies -> study + es)
            if word_lower.endswith('ies') and lemma.endswith('y'):
                detected_suffix = 'es'
            elif word_lower.endswith('ed') and lemma.endswith('y'):
                detected_suffix = 'ed'
            elif word_lower.endswith('s'):
                detected_suffix = 's'
            elif word_lower.endswith('ed'):
                detected_suffix = 'ed'
            elif word_lower.endswith('ing'):
                detected_suffix = 'ing'
    else:
        # Fallback to rule-based prefix/suffix stripping
        prefixes = ['un', 're', 'dis', 'in', 'im', 'mis', 'pre', 'non', 'anti']
        suffixes = ['ness', 'less', 'ful', 'ing', 'ed', 'ly', 'es', 's', 'ment', 'able', 'ish']
        
        # 1. Extract prefix (skip base verbs read/run/like/live)
        for p in prefixes:
            if word_lower.startswith(p) and word_lower not in ('read', 'run', 'like', 'live'):
                if len(word_lower) > len(p) + 2:
                    detected_prefix = p
                    root = word_lower[len(p):]
                    break
                
        # 2. Extract suffix
        for s in suffixes:
            if root.endswith(s) and len(root) > len(s) + 2:
                detected_suffix = s
                root = root[:-len(s)]
                # Revert spelling variations
                if s in ('ed', 'es') and root.endswith('i'):
                    root = root[:-1] + 'y'
                break
                
        # Fallback root to lemma if decomposition was trivial
        if not detected_prefix and not detected_suffix:
            root = lemma
            
    # 3. Determine grammatical aspect / number features
    feature = None
    pos_lower = pos_category.lower()
    
    # Normalize spelling variations for suffix key
    suffix_key = 's' if detected_suffix in ('s', 'es', 'ies') else detected_suffix
    
    if pos_lower == 'verb':
        if suffix_key == 'ing' or word_lower.endswith('ing'):
            feature = 'Continuous'
        elif suffix_key == 'ed' or word_lower.endswith('ed') or word_lower in ('was', 'were', 'had', 'did', 'ate', 'went', 'ran', 'saw', 'spoke', 'slept', 'drank'):
            feature = 'Past'
        elif suffix_key == 's' or word_lower.endswith('s'):
            feature = '3rdPersonPresentSingular'
        else:
            feature = 'Present'
    elif pos_lower == 'noun':
        if suffix_key == 's' or word_lower.endswith('s'):
            feature = 'Plural'
        else:
            feature = 'Singular'
            
    return {
        'word': word,
        'stem': stem,
        'lemma': lemma,
        'decomposition': {
            'prefix': detected_prefix,
            'root': root,
            'suffix': detected_suffix
        },
        'feature': feature
    }
