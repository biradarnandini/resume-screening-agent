from pathlib import Path
import csv
import json

from app.resume_parser import load_resumes

from app.scorer import (
    calculate_similarity,
    calculate_skill_match,
    calculate_experience_score,
    calculate_education_score,
    calculate_final_score,
    get_matched_skills
)

from app.llm_reasoner import (
    generate_candidate_reasoning
)


# ============================================================
# LOAD JOB DESCRIPTION
# ============================================================

jd_path = Path(
    "data/job_description.txt"
)

jd_text = jd_path.read_text(
    encoding="utf-8"
)


# ============================================================
# LOAD RESUMES
# ============================================================

resumes = load_resumes(
    "data/resumes"
)


# ============================================================
# SCREEN CANDIDATES
# ============================================================

results = []


for resume in resumes:

    similarity_score = calculate_similarity(
        jd_text,
        resume["text"]
    )

    skill_score = calculate_skill_match(
        jd_text,
        resume["text"]
    )

    experience_score = calculate_experience_score(
        jd_text,
        resume["text"]
    )

    education_score = calculate_education_score(
        jd_text,
        resume["text"]
    )

    final_score = calculate_final_score(
        jd_text,
        resume["text"]
    )

    matched_skills = get_matched_skills(
        jd_text,
        resume["text"]
    )


    # ========================================================
    # RECOMMENDATION
    # ========================================================

    if final_score >= 70:

        recommendation = "STRONG MATCH"

    elif final_score >= 45:

        recommendation = "GOOD MATCH"

    elif final_score >= 25:

        recommendation = "MODERATE MATCH"

    else:

        recommendation = "WEAK MATCH"


    # ========================================================
    # AI REASONING
    # ========================================================

    try:

        reasoning = generate_candidate_reasoning(

            candidate_name=resume["filename"],

            resume_text=resume["text"],

            similarity_score=similarity_score,

            skill_score=skill_score,

            experience_score=experience_score,

            education_score=education_score,

            final_score=final_score,

            matched_skills=", ".join(
                matched_skills
            ),

            recommendation=recommendation
        )

    except Exception as error:

        reasoning = (
            "AI reasoning unavailable: "
            + str(error)
        )


    # ========================================================
    # SAVE RESULT
    # ========================================================

    results.append({

        "candidate":
            resume["filename"],

        "similarity_score":
            similarity_score,

        "skill_match":
            skill_score,

        "experience_score":
            experience_score,

        "education_score":
            education_score,

        "final_score":
            final_score,

        "matched_skills":
            ", ".join(matched_skills),

        "recommendation":
            recommendation,

        "reasoning":
            reasoning
    })


# ============================================================
# RANK
# ============================================================

results.sort(
    key=lambda candidate:
    candidate["final_score"],
    reverse=True
)


for rank, candidate in enumerate(
    results,
    start=1
):

    candidate["rank"] = rank


# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\n")

print("=" * 110)

print(
    "RESUME SCREENING RESULTS"
)

print("=" * 110)


for candidate in results:

    print(
        f"\nRank: "
        f"{candidate['rank']}"
    )

    print(
        f"Candidate: "
        f"{candidate['candidate']}"
    )

    print(
        f"Similarity Score: "
        f"{candidate['similarity_score']}"
    )

    print(
        f"Skill Match: "
        f"{candidate['skill_match']}%"
    )

    print(
        f"Experience Score: "
        f"{candidate['experience_score']}%"
    )

    print(
        f"Education Score: "
        f"{candidate['education_score']}%"
    )

    print(
        f"Final Score: "
        f"{candidate['final_score']}"
    )

    print(
        "Matched Skills: "
        + (
            candidate["matched_skills"]
            if candidate["matched_skills"]
            else "None"
        )
    )

    print(
        f"Recommendation: "
        f"{candidate['recommendation']}"
    )

    print(
        f"AI Reasoning: "
        f"{candidate['reasoning']}"
    )

    print("-" * 110)


# ============================================================
# OUTPUT DIRECTORY
# ============================================================

output_folder = Path(
    "outputs"
)

output_folder.mkdir(
    exist_ok=True
)


# ============================================================
# CSV OUTPUT
# ============================================================

csv_path = (
    output_folder
    / "ranked_candidates.csv"
)


fieldnames = [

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
]


with csv_path.open(
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    writer.writerows(
        results
    )


# ============================================================
# JSON OUTPUT
# ============================================================

json_path = (
    output_folder
    / "ranked_candidates.json"
)


with json_path.open(
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        results,
        file,
        indent=4
    )


# ============================================================
# FINISHED
# ============================================================

print("\n")

print("=" * 110)

print(
    "Output files created:"
)

print(
    "outputs/ranked_candidates.csv"
)

print(
    "outputs/ranked_candidates.json"
)

print("=" * 110)