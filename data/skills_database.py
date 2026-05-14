"""
Master database of skills organized by category.
Used by skill_extractor.py to identify relevant terms in resume and JD text.
"""

TECHNICAL_SKILLS = {
    "programming_languages": [
        "python", "javascript", "typescript", "java", "c++", "c#", "go",
        "rust", "kotlin", "swift", "php", "ruby", "scala", "r", "matlab",
        "bash", "sql", "html", "css"
    ],
    "web_frameworks": [
        "react", "next.js", "nextjs", "angular", "vue", "django", "flask",
        "fastapi", "express", "node.js", "nodejs", "spring", "laravel",
        "tailwind", "bootstrap"
    ],
    "databases": [
        "mysql", "postgresql", "mongodb", "redis", "sqlite", "oracle",
        "cassandra", "dynamodb", "firebase", "supabase", "elasticsearch"
    ],
    "ml_ai": [
        "machine learning", "deep learning", "neural network", "nlp",
        "natural language processing", "computer vision", "tensorflow",
        "pytorch", "keras", "scikit-learn", "sklearn", "xgboost", "lightgbm",
        "pandas", "numpy", "matplotlib", "seaborn", "random forest",
        "logistic regression", "classification", "regression", "clustering",
        "feature engineering", "model training", "data preprocessing",
        "rag", "langchain", "generative ai", "llm", "transformers", "huggingface"
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ci/cd",
        "jenkins", "github actions", "vercel", "linux", "git", "github", "heroku"
    ],
    "data": [
        "data analysis", "data science", "data engineering", "etl", "spark",
        "hadoop", "tableau", "power bi", "data visualization", "statistical analysis"
    ]
}

SOFT_SKILLS = [
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management", "collaboration", "adaptability",
    "creativity", "attention to detail", "project management", "agile", "scrum"
]

ALL_TECHNICAL_SKILLS = list(set(
    skill for skills in TECHNICAL_SKILLS.values() for skill in skills
))
