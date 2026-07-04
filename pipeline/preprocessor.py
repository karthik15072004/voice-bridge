import string
import nltk

def preprocess_text(text):
    """
    Normalizes the raw text by trimming whitespace and adjusting line endings.
    """
    return text.strip()

def clean_and_tokenize(text):
    """
    Removes punctuation (retains apostrophes for contractions like I'm, she's) 
    and splits the string into a list of words using NLTK's word_tokenize.
    """
    # Remove punctuation except apostrophes
    punctuation_to_remove = string.punctuation.replace("'", "")
    translator = str.maketrans('', '', punctuation_to_remove)
    cleaned_text = text.translate(translator)
    
    # Tokenize
    tokens = nltk.word_tokenize(cleaned_text)
    return tokens

def segment_sentences(text):
    """
    Splits unpunctuated transcripts into distinct logical sentences/clauses 
    based on NLTK's sent_tokenize and speech transition triggers (pronouns, greetings).
    """
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')
        
    initial_sents = nltk.sent_tokenize(text.strip())
    
    # If the input text has sentence-ending punctuation, trust NLTK's sentence tokenization directly
    if any(c in text for c in ('.', '?', '!')):
        return [s.strip() for s in initial_sents if s.strip()]
        
    final_sents = []
    
    # Transition words that start new clauses in continuous English speech
    split_triggers = {'i', 'he', 'she', 'we', 'they', 'you', 'it', 'good', 'hello', 'thank', 'welcome', 'this'}
    
    for sent in initial_sents:
        words = sent.split()
        if not words:
            continue
            
        current_segment = [words[0]]
        for word in words[1:]:
            clean_word = word.strip(".,!?\"'").lower()
            # Do not split on 'you' if the previous word was 'thank'
            is_thank_you = (clean_word == 'you' and current_segment and current_segment[-1].strip(".,!?\"'").lower() == 'thank')
            if clean_word in split_triggers and not is_thank_you:
                final_sents.append(" ".join(current_segment))
                current_segment = [word]
            else:
                current_segment.append(word)
        if current_segment:
            final_sents.append(" ".join(current_segment))
            
    return [s.strip() for s in final_sents if s.strip()]
