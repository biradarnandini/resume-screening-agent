# AI Resume Screening Agent

An automated resume screening system that evaluates and ranks candidates against a job description.

## Problem

Recruiters may need to review many resumes for one job opening. Manual screening can be time-consuming and inconsistent.

This project automates the initial screening process by comparing candidate resumes with job requirements and generating a ranked list.

## Features

- Resume parsing
- Job description analysis
- Skill matching
- Resume/JD similarity scoring
- Experience scoring
- Education scoring
- Weighted final score
- Candidate ranking
- Match recommendation
- CSV output
- JSON output

## How It Works

```text
Job Description
       |
       v
Extract Requirements
       |
       v
Read Candidate Resumes
       |
       v
Resume Screening Engine
       |
       +--> Similarity Score
       +--> Skill Match
       +--> Experience Score
       +--> Education Score
       |
       v
Weighted Final Score
       |
       v
Candidate Ranking
       |
       +--> CSV Output
       +--> JSON Output