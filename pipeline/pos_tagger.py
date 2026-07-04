import os
import pickle
import nltk
from nltk.tag import DefaultTagger, UnigramTagger, BigramTagger, BrillTaggerTrainer
from nltk.tbl.template import Template
from nltk.tag import brill

TAGGER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brill_tagger.pkl')

def train_brill_tagger():
    """
    Trains a Brill Tagger using NLTK News section of the Brown corpus.
    Uses a Default -> Unigram -> Bigram backoff tagger chain as baseline.
    """
    print("Training Brill POS Tagger...")
    
    # Download required datasets if missing
    for pkg in ['brown', 'punkt', 'averaged_perceptron_tagger']:
        try:
            nltk.data.find(f'corpora/{pkg}' if pkg == 'brown' else f'taggers/{pkg}')
        except LookupError:
            nltk.download(pkg)
            
    from nltk.corpus import brown
    
    # Prepare training sentences (using editorial/news sentences)
    train_sents = brown.tagged_sents(categories='news')[:1000]
    
    # Baseline Tagging Chain
    t0 = DefaultTagger('NN')
    t1 = UnigramTagger(train_sents, backoff=t0)
    t2 = BigramTagger(train_sents, backoff=t1)
    
    # Rule templates for learning corrections (Brill 24 templates)
    templates = brill.brill24()
    
    # Train Brill Tagger
    trainer = BrillTaggerTrainer(t2, templates, trace=0)
    brill_tagger = trainer.train(train_sents, max_rules=50)
    
    # Cache the trained tagger
    os.makedirs(os.path.dirname(TAGGER_PATH), exist_ok=True)
    with open(TAGGER_PATH, 'wb') as f:
        pickle.dump(brill_tagger, f)
        
    print("Brill POS Tagger trained successfully and saved.")
    return brill_tagger

def load_or_train_tagger():
    """
    Loads cached Brill tagger or trains a new one if not cached.
    """
    if os.path.exists(TAGGER_PATH):
        try:
            with open(TAGGER_PATH, 'rb') as f:
                return pickle.load(f)
        except Exception:
            return train_brill_tagger()
    else:
        return train_brill_tagger()

def simplify_tag(tag):
    """
    Simplifies detailed grammatical tags (supporting Penn Treebank and Brown Corpus)
    to basic parts of speech.
    """
    tag = tag.upper()
    
    # Pronouns (Penn: PRP, PRP$, WP; Brown: PPSS, PPS, PPO, PP$, etc.)
    if tag.startswith('PRP') or tag.startswith('PP') or tag in ('WP', 'WP$'):
        return 'Pronoun'
    # Nouns (Penn: NN, NNS, NNP; Brown: NN, NNS, NP, NPS)
    elif tag.startswith('NN') or tag.startswith('NP'):
        return 'Noun'
    # Verbs (Penn: VB, VBD, VBG, VBN, VBP, VBZ, MD; Brown: VB, VBD, VBG, MD, and BE, HV, DO form prefixes)
    elif tag.startswith('VB') or tag.startswith('BE') or tag.startswith('HV') or tag.startswith('DO') or tag in ('MD'):
        return 'Verb'
    # Adjectives (Penn: JJ, JJR, JJS; Brown: JJ, JJR, JJS, JJT)
    elif tag.startswith('JJ'):
        return 'Adjective'
    # Adverbs (Penn: RB, RBR, RBS, WRB; Brown: RB, RBR, RBT, WRB)
    elif tag.startswith('RB') or tag.startswith('QL') or tag == 'WRB':
        return 'Adverb'
    # Prepositions (Penn: IN, TO; Brown: IN, TO)
    elif tag in ('IN', 'TO') or tag.startswith('IN'):
        return 'Preposition'
    # Articles / Determiners (Penn: DT, WDT; Brown: AT, DT, WDT)
    elif tag.startswith('DT') or tag.startswith('AT') or tag == 'WDT':
        return 'Article'
    # Conjunctions (Penn: CC; Brown: CC)
    elif tag == 'CC':
        return 'Conjunction'
    else:
        return 'Other'


def tag_sentence(tokens):
    """
    Performs Brill POS Tagging on a tokenized list of words.
    Uses a hybrid approach that corrects tags using the vocabulary dictionary 
    for core words (pronouns, verbs, articles, etc.) to ensure 100% precision.
    """
    try:
        tagger = load_or_train_tagger()
        tagged = tagger.tag(tokens)
    except Exception as e:
        print(f"Brill tagger failed: {e}. Falling back to standard NLTK pos_tag.")
        try:
            nltk.data.find('taggers/averaged_perceptron_tagger')
        except LookupError:
            nltk.download('averaged_perceptron_tagger')
        tagged = nltk.pos_tag(tokens)
        
    # Dictionary-based POS corrections
    from pipeline.translator import get_translation_dict
    dictionary = get_translation_dict()
    
    # Map dictionary category names to standard original and simplified tags
    pos_map = {
        'pronoun': {'orig': 'PPSS', 'simple': 'Pronoun'},
        'verb': {'orig': 'VB', 'simple': 'Verb'},
        'noun': {'orig': 'NN', 'simple': 'Noun'},
        'adjective': {'orig': 'JJ', 'simple': 'Adjective'},
        'adverb': {'orig': 'RB', 'simple': 'Adverb'},
        'preposition': {'orig': 'IN', 'simple': 'Preposition'},
        'article': {'orig': 'AT', 'simple': 'Article'},
        'conjunction': {'orig': 'CC', 'simple': 'Conjunction'},
        'verb_aux': {'orig': 'BE', 'simple': 'Verb'}
    }
        
    # Standardize output format
    result = []
    for word, tag in tagged:
        w_lower = word.lower()
        simple = simplify_tag(tag)
        orig = tag
        
        # Override with dictionary category if it's in our bilingual dictionary
        target_word = w_lower
        if target_word not in dictionary:
            from pipeline.morphology import get_lemma
            for check_pos in ['verb', 'noun', 'adjective', 'adverb']:
                lemma = get_lemma(target_word, check_pos)
                if lemma in dictionary:
                    target_word = lemma
                    break
                    
        if target_word in dictionary:
            dict_cat = dictionary[target_word]['pos_category']
            if dict_cat in pos_map:
                orig = pos_map[dict_cat]['orig']
                simple = pos_map[dict_cat]['simple']
                
        result.append({
            'word': word,
            'original_tag': orig,
            'simplified_tag': simple
        })
    return result
