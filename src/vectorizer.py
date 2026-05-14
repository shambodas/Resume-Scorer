"""
TF-IDF Vectorization + Cosine Similarity

This is the core ML component of the project.

TF-IDF (Term Frequency - Inverse Document Frequency):
- TF: how often a word appears in THIS document
- IDF: how rare the word is across ALL documents
- TF-IDF score = TF * IDF
- High score = word is frequent in this doc but rare overall = important/distinctive

Cosine Similarity:
- Represents each document as a vector in high-dimensional space
- Measures the angle between the two vectors
- 1.0 = identical direction = perfectly similar
- 0.0 = perpendicular = completely different
- We use this to measure how similar resume and JD are as whole documents

Why TF-IDF and not simple word count?
- Simple word count rewards common words ("the", "and") even with stopword removal
- TF-IDF rewards words that are distinctive to the specific document
- Much better at capturing what a document is actually "about"
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.preprocessor import clean_text


def compute_tfidf_similarity(text1: str, text2: str) -> dict:
    """
    Compute TF-IDF cosine similarity between two documents.

    Steps:
    1. Clean both texts
    2. Fit TfidfVectorizer on both documents together (shared vocabulary)
    3. Transform each document into a TF-IDF vector
    4. Compute cosine similarity between the two vectors

    Returns similarity score (0.0 to 1.0) and top TF-IDF terms from each doc.
    """
    cleaned1 = clean_text(text1)
    cleaned2 = clean_text(text2)

    # Fit on corpus of both documents so vocabulary is shared
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),   # unigrams and bigrams
        max_features=500,      # top 500 features by TF-IDF score
        stop_words='english',  # sklearn built-in stopword removal
        min_df=1               # include terms that appear at least once
    )

    tfidf_matrix = vectorizer.fit_transform([cleaned1, cleaned2])

    # Similarity between doc 0 (resume) and doc 1 (JD)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

    # Get feature names and scores for interpretability
    feature_names = vectorizer.get_feature_names_out()

    # Top terms from JD (document index 1) — these are what JD cares about most
    jd_vector      = tfidf_matrix[1].toarray()[0]
    top_jd_indices = jd_vector.argsort()[-20:][::-1]
    top_jd_terms   = [feature_names[i] for i in top_jd_indices if jd_vector[i] > 0]

    # Top terms from resume (document index 0)
    resume_vector      = tfidf_matrix[0].toarray()[0]
    top_resume_indices = resume_vector.argsort()[-20:][::-1]
    top_resume_terms   = [feature_names[i] for i in top_resume_indices if resume_vector[i] > 0]

    return {
        "similarity_score":   round(float(similarity), 4),
        "similarity_percent": round(float(similarity) * 100, 1),
        "top_jd_terms":       top_jd_terms,
        "top_resume_terms":   top_resume_terms
    }
