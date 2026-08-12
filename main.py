import csv
import json
from pathlib import Path

from app.resume_parser import load_resumes
from app.scorer import (
    calculate_similarity,
    calculate_skill_match,
    calculate_experience_score,
    calculate_education_score,
    calculate_final_score,
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

JD_PATH = BASE_DIR / "data" / "job_description.txt"
RESUME_DIR = BASE_DIR / "data" / "resumes"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)


# ============================================================
# LOAD JOB DESCRIPTION
# ============================================================

with open(JD_PATH, "r", encoding="utf-8") as file:
    jd_text = file.read()


# ============================================================
# LOAD RESUMES
# ============================================================

resumes = load_resumes(str(RESUME_DIR))


# ============================================================
# SCREEN CANDIDATES
# ============================================================

results = []

for resume in resumes:

    candidate_name = resume["filename"]
    resume_text = resume["text"]

    # --------------------------------------------------------
    # Similarity
    # --------------------------------------------------------

    similarity_score = calculate_similarity(
        jd_text,
        resume_text
    )

    # --------------------------------------------------------
    # Skill Match
    # --------------------------------------------------------

    skill_result = calculate_skill_match(
        jd_text,
        resume_text
    )

    if isinstance(skill_result, tuple):

        skill_score = skill_result[0]
        matched_skills = skill_result[1]

    else:

        skill_score = skill_result
        matched_skills = []

    # --------------------------------------------------------
    # Experience
    # --------------------------------------------------------

    experience_score = calculate_experience_score(
        jd_text,
        resume_text
    )

    # --------------------------------------------------------
    # Education
    # --------------------------------------------------------

    education_score = calculate_education_score(
        jd_text,
        resume_text
    )

    # --------------------------------------------------------
    # FINAL SCORE
    #
    # IMPORTANT:
    # Your scorer.py already calculates the final score
    # internally using jd_text and resume_text.
    # --------------------------------------------------------

    final_score = calculate_final_score(
        jd_text,
        resume_text
    )

    # --------------------------------------------------------
    # Recommendation
    # --------------------------------------------------------

    if final_score >= 70:

        recommendation = "STRONG MATCH"

    elif final_score >= 45:

        recommendation = "GOOD MATCH"

    elif final_score >= 25:

        recommendation = "MODERATE MATCH"

    else:

        recommendation = "WEAK MATCH"

    # --------------------------------------------------------
    # Rule-based AI-free reasoning
    # --------------------------------------------------------

    if final_score >= 70:

        reasoning = (
            "Strong candidate with excellent alignment across "
            "skills, experience, education, and job requirements."
        )

    elif final_score >= 45:

        reasoning = (
            "Good candidate with several relevant skills and "
            "reasonable alignment with the job requirements."
        )

    elif final_score >= 25:

        reasoning = (
            "Moderate candidate with some relevant skills, "
            "but noticeable gaps in the required qualifications."
        )

    else:

        reasoning = (
            "Weak match with significant gaps between the "
            "candidate profile and job requirements."
        )

    # --------------------------------------------------------
    # Save result
    # --------------------------------------------------------

    results.append({

        "candidate": candidate_name,

        "similarity_score": round(
            similarity_score,
            2
        ),

        "skill_match": round(
            skill_score,
            2
        ),

        "experience_score": round(
            experience_score,
            2
        ),

        "education_score": round(
            education_score,
            2
        ),

        "final_score": round(
            final_score,
            2
        ),

        "matched_skills": matched_skills,

        "recommendation": recommendation,

        "reasoning": reasoning
    })


# ============================================================
# RANK CANDIDATES
# ============================================================

results.sort(
    key=lambda x: x["final_score"],
    reverse=True
)


# ============================================================
# DISPLAY RESULTS
# ============================================================

print()
print("=" * 100)
print("RESUME SCREENING RESULTS")
print("=" * 100)

for rank, result in enumerate(results, start=1):

    matched = result["matched_skills"]

    if isinstance(matched, list):

        matched_text = (
            ", ".join(matched)
            if matched
            else "None"
        )

    else:

        matched_text = str(matched)

    print()
    print(f"Rank: {rank}")
    print(f"Candidate: {result['candidate']}")
    print(
        f"Similarity Score: "
        f"{result['similarity_score']}"
    )
    print(
        f"Skill Match: "
        f"{result['skill_match']}%"
    )
    print(
        f"Experience Score: "
        f"{result['experience_score']}%"
    )
    print(
        f"Education Score: "
        f"{result['education_score']}%"
    )
    print(
        f"Final Score: "
        f"{result['final_score']}"
    )
    print(
        f"Matched Skills: "
        f"{matched_text}"
    )
    print(
        f"Recommendation: "
        f"{result['recommendation']}"
    )
    print(
        f"Reasoning: "
        f"{result['reasoning']}"
    )

    print("-" * 100)


# ============================================================
# CSV OUTPUT
# ============================================================

csv_path = OUTPUT_DIR / "ranked_candidates.csv"

with open(
    csv_path,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "rank",
        "candidate",
        "similarity_score",
        "skill_match",
        "experience_score",
        "education_score",
        "final_score",
        "matched_skills",
        "recommendation",
        "reasoning"
    ])

    for rank, result in enumerate(
        results,
        start=1
    ):

        matched = result["matched_skills"]

        if isinstance(matched, list):

            matched = ", ".join(matched)

        writer.writerow([
            rank,
            result["candidate"],
            result["similarity_score"],
            result["skill_match"],
            result["experience_score"],
            result["education_score"],
            result["final_score"],
            matched,
            result["recommendation"],
            result["reasoning"]
        ])


# ============================================================
# JSON OUTPUT
# ============================================================

json_path = OUTPUT_DIR / "ranked_candidates.json"

json_results = []

for rank, result in enumerate(
    results,
    start=1
):

    item = result.copy()

    item["rank"] = rank

    json_results.append(item)


with open(
    json_path,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        json_results,
        file,
        indent=4
    )


# ============================================================
# COMPLETE
# ============================================================

print()
print("=" * 100)
print("Output files created:")
print(csv_path)
print(json_path)
print("=" * 100)