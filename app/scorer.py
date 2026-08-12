import math
import re
from collections import Counter


COMMON_SKILLS = [
    "java",
    "core java",
    "sql",
    "mysql",
    "html",
    "css",
    "javascript",
    "spring boot",
    "rest api",
    "git",
    "github",
    "jdbc",
    "jpa",
    "hibernate",
    "maven",
    "react",
    "angular"
]


def tokenize(text):
    """Convert text into lowercase words."""
    return re.findall(
        r"\b[a-zA-Z][a-zA-Z+#.-]*\b",
        text.lower()
    )


def calculate_similarity(jd_text, resume_text):
    """Calculate TF-IDF cosine similarity."""

    jd_words = tokenize(jd_text)
    resume_words = tokenize(resume_text)

    documents = [jd_words, resume_words]

    vocabulary = set(jd_words + resume_words)

    if not vocabulary:
        return 0.0

    vectors = []

    for document in documents:

        word_count = Counter(document)
        total_words = len(document)

        vector = {}

        for word in vocabulary:

            tf = word_count[word] / total_words

            document_frequency = sum(
                1
                for doc in documents
                if word in doc
            )

            idf = math.log(
                (len(documents) + 1)
                / (document_frequency + 1)
            ) + 1

            vector[word] = tf * idf

        vectors.append(vector)

    jd_vector = vectors[0]
    resume_vector = vectors[1]

    dot_product = sum(
        jd_vector[word] * resume_vector[word]
        for word in vocabulary
    )

    jd_magnitude = math.sqrt(
        sum(value ** 2 for value in jd_vector.values())
    )

    resume_magnitude = math.sqrt(
        sum(value ** 2 for value in resume_vector.values())
    )

    if jd_magnitude == 0 or resume_magnitude == 0:
        return 0.0

    similarity = (
        dot_product
        / (jd_magnitude * resume_magnitude)
    )

    return round(similarity * 100, 2)


def get_required_skills(jd_text):
    """Find skills mentioned in the job description."""

    jd_lower = jd_text.lower()

    return [
        skill
        for skill in COMMON_SKILLS
        if skill in jd_lower
    ]


def get_matched_skills(jd_text, resume_text):
    """Find JD skills that are also present in the resume."""

    required_skills = get_required_skills(jd_text)

    resume_lower = resume_text.lower()

    return [
        skill
        for skill in required_skills
        if skill in resume_lower
    ]


def calculate_skill_match(jd_text, resume_text):
    """Calculate percentage of required skills matched."""

    required_skills = get_required_skills(jd_text)

    if not required_skills:
        return 0.0

    matched_skills = get_matched_skills(
        jd_text,
        resume_text
    )

    return round(
        (len(matched_skills) / len(required_skills)) * 100,
        2
    )


def calculate_final_score(jd_text, resume_text):
    """
    Calculate final candidate score.

    60% TF-IDF similarity
    40% skill matching
    """

    similarity_score = calculate_similarity(
        jd_text,
        resume_text
    )

    skill_score = calculate_skill_match(
        jd_text,
        resume_text
    )

    final_score = (
        similarity_score * 0.60
        + skill_score * 0.40
    )

    return round(final_score, 2)