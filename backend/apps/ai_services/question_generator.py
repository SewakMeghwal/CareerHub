import json
from .quota import check_and_invoke_ai


def generate_interview_questions_with_ai(
    user,
    job_role: str,
    experience_level: str,
    interview_type: str,
    difficulty: str,
    count: int = 5,
) -> list:
    """Generate tailored interview questions using the configured AI provider."""
    system_prompt = (
        "You are a technical interviewer. Generate realistic interview questions tailored to the candidate profile. "
        "Return strict JSON with key 'questions', an array of objects with: "
        "category (string), question_text (string), expected_topics (list of strings)."
    )
    user_prompt = json.dumps(
        {
            "job_role": job_role,
            "experience_level": experience_level,
            "interview_type": interview_type,
            "difficulty": difficulty,
            "count": count,
        }
    )
    resp = check_and_invoke_ai(
        user=user,
        feature="interview_question_generation",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        json_mode=True,
        temperature=0.5,
    )
    data = resp.parsed_json or {}
    questions = data.get("questions") or []
    return questions[:count]
