from pathlib import Path

from app.resume_parser import load_resumes
from app.scorer import (
    calculate_final_score,
    calculate_similarity,
    calculate_skill_match,
    get_matched_skills
)


jd_path = Path("data/job_description.txt")

jd_text = jd_path.read_text(
    encoding="utf-8"
)

resumes = load_resumes("data/resumes")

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

    final_score = calculate_final_score(
        jd_text,
        resume["text"]
    )

    matched_skills = get_matched_skills(
        jd_text,
        resume["text"]
    )

    results.append({
        "filename": resume["filename"],
        "similarity": similarity_score,
        "skill_match": skill_score,
        "final_score": final_score,
        "matched_skills": matched_skills
    })


# Rank highest score first
results.sort(
    key=lambda candidate: candidate["final_score"],
    reverse=True
)


print("\n" + "=" * 100)
print("RESUME SCREENING RESULTS")
print("=" * 100)


for rank, candidate in enumerate(results, start=1):

    score = candidate["final_score"]

    if score >= 70:
        recommendation = "STRONG MATCH"
    elif score >= 45:
        recommendation = "GOOD MATCH"
    elif score >= 25:
        recommendation = "MODERATE MATCH"
    else:
        recommendation = "WEAK MATCH"

    print(f"\nRank: {rank}")
    print(f"Candidate: {candidate['filename']}")
    print(f"Similarity Score: {candidate['similarity']}")
    print(f"Skill Match: {candidate['skill_match']}%")
    print(f"Final Score: {score}")
    print(
        "Matched Skills:",
        ", ".join(candidate["matched_skills"])
        if candidate["matched_skills"]
        else "None"
    )
    print(f"Recommendation: {recommendation}")
    print("-" * 100)