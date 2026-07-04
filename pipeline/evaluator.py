import fractions

# Monkey patch fractions.Fraction for Python 3.12 compatibility with NLTK BLEU
# Python 3.12 removed the private '_normalize' parameter from Fraction.__new__
original_fraction_new = fractions.Fraction.__new__
def patched_fraction_new(cls, *args, **kwargs):
    kwargs.pop('_normalize', None)
    return original_fraction_new(cls, *args, **kwargs)
fractions.Fraction.__new__ = patched_fraction_new

import nltk
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction

def calculate_bleu(translated_text, reference_texts):
    """
    Calculates the sentence-level BLEU score (as a percentage, 0-100) 
    between the translated Telugu sentence and a list of reference translations.
    """
    if not reference_texts:
        return 0.0
        
    try:
        # Clean and tokenize (split by spaces) candidate and references
        candidate_tokens = translated_text.replace('.', '').replace('?', '').replace('!', '').strip().split()
        reference_tokens_list = [
            ref.replace('.', '').replace('?', '').replace('!', '').strip().split() 
            for ref in reference_texts
        ]
        
        # Use Chencherry smoothing method 1 for short sentences
        smoothing = SmoothingFunction()
        score = sentence_bleu(
            reference_tokens_list, 
            candidate_tokens, 
            smoothing_function=smoothing.method1
        )
        
        return round(score * 100, 2)
    except Exception as e:
        print(f"BLEU calculation warning: {e}. Returning fallback estimate.")
        # Fallback simple overlap calculation
        candidate_tokens = translated_text.lower().replace('.', '').replace('?', '').replace('!', '').strip().split()
        if not candidate_tokens:
            return 0.0
        overlaps = 0
        ref_tokens_sets = [
            set(ref.lower().replace('.', '').replace('?', '').replace('!', '').strip().split())
            for ref in reference_texts
        ]
        for token in candidate_tokens:
            if any(token in r_set for r_set in ref_tokens_sets):
                overlaps += 1
        return round((overlaps / len(candidate_tokens)) * 100, 2)

