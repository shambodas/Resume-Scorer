"""
Text cleaning and normalization pipeline.
Handles: lowercasing, URL removal, punctuation, stopwords, bigrams.
No NLTK dependency — uses a built-in stopword set.
"""

import re

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "can", "i", "you", "he", "she", "we", "they",
    "it", "my", "your", "his", "her", "our", "their", "this", "that",
    "not", "no", "so", "very", "just", "also", "about", "if", "only",
    "what", "which", "who", "any", "all", "s", "t", "re", "ve", "ll"
}


def clean_text(text: str) -> str:
    """Full cleaning pipeline — returns lowercase normalized text."""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'http\S+|www\S+', '', text)         # remove URLs
    text = re.sub(r'\S+@\S+', '', text)                 # remove emails
    text = text.replace('-', ' ')                        # hyphen to space
    text = re.sub(r'[^\w\s\.]', ' ', text)              # remove punctuation
    text = re.sub(r'\b\d+\b', '', text)                 # remove lone numbers
    text = re.sub(r'\s+', ' ', text).strip()            # collapse whitespace
    return text


def tokenize(text: str) -> list:
    """Tokenize and remove stopwords."""
    tokens = clean_text(text).split()
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def get_ngrams(text: str) -> list:
    """Return unigrams + bigrams for multi-word skill detection."""
    tokens = tokenize(text)
    bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)]
    return tokens + bigrams
