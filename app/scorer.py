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

        if total_words == 0:
            vectors.append({})
            continue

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
        jd_vector.get(word, 0) * resume_vector.get(word, 0)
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


def calculate_experience_score(jd_text, resume_text):
    """
    Compare candidate experience with the experience
    requirement in the job description.
    """

    jd_lower = jd_text.lower()
    resume_lower = resume_text.lower()

    # Extract maximum required years from JD.
    jd_year_matches = re.findall(
        r"(\d+(?:\.\d+)?)\s*(?:-|to)?\s*(\d+(?:\.\d+)?)?\s*years?",
        jd_lower
    )

    required_years = 0.0

    if jd_year_matches:
        first_match = jd_year_matches[0]

        try:
            first_year = float(first_match[0])
            second_year = (
                float(first_match[1])
                if first_match[1]
                else first_year
            )

            # For "0–2 years", use the upper bound: 2.
            required_years = max(
                first_year,
                second_year
            )

        except ValueError:
            required_years = 0.0

    # Extract candidate's years of experience.
    resume_year_matches = re.findall(
        r"(\d+(?:\.\d+)?)\s*years?",
        resume_lower
    )

    candidate_years = 0.0

    if resume_year_matches:
        try:
            candidate_years = max(
                float(year)
                for year in resume_year_matches
            )
        except ValueError:
            candidate_years = 0.0

    # Convert months to approximate years.
    month_matches = re.findall(
        r"(\d+)\s*months?",
        resume_lower
    )

    if month_matches:
        try:
            month_years = max(
                float(months) / 12
                for months in month_matches
            )

            candidate_years = max(
                candidate_years,
                month_years
            )

        except ValueError:
            pass

    # Fresher = 0 years.
    if "fresher" in resume_lower:
        candidate_years = 0.0

    # If JD does not specify a meaningful experience
    # requirement, don't penalize candidates.
    if required_years == 0:
        return 100.0

    # Candidate meets or exceeds requirement.
    if candidate_years >= required_years:
        return 100.0

    # Partial experience match.
    return round(
        (candidate_years / required_years) * 100,
        2
    )


def calculate_education_score(jd_text, resume_text):
    """
    Compare the candidate's education with the
    education requirement in the JD.
    """

    jd_lower = jd_text.lower()
    resume_lower = resume_text.lower()

    relevant_degrees = [
        "computer science",
        "information technology",
        "information science",
        "software engineering"
    ]

    # Check whether JD asks for a relevant technical degree.
    jd_requires_technical_degree = any(
        degree in jd_lower
        for degree in relevant_degrees
    )

    if not jd_requires_technical_degree:
        return 100.0

    # Exact/relevant field match.
    for degree in relevant_degrees:
        if degree in resume_lower:
            return 100.0

    # Other engineering degree gets partial credit.
    if "engineering" in resume_lower:
        return 50.0

    return 0.0


def calculate_final_score(jd_text, resume_text):
    """
    Calculate final candidate score.

    40% NLP similarity
    30% skill match
    20% experience match
    10% education match
    """

    similarity_score = calculate_similarity(
        jd_text,
        resume_text
    )

    skill_score = calculate_skill_match(
        jd_text,
        resume_text
    )

    experience_score = calculate_experience_score(
        jd_text,
        resume_text
    )

    education_score = calculate_education_score(
        jd_text,
        resume_text
    )

    final_score = (
        similarity_score * 0.40
        + skill_score * 0.30
        + experience_score * 0.20
        + education_score * 0.10
    )

    return round(final_score, 2)