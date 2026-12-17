import json
from .quota import check_and_invoke_ai


def evaluate_interview_answer(
    user,
    job_role: str,
    experience_level: str,
    question_text: str,
    answer_text: str,
) -> dict:
    """Evaluate a candidate's mock interview answer across 5 rubric dimensions."""
    system_prompt = (
        "You are an expert technical & behavioral interview evaluator. Score the candidate answer from 0 to 100 on: "
        "technical_score, communication_score, clarity_score, completeness_score, problem_solving_score. "
        "Return strict JSON with those 5 integer keys plus: feedback_summary (string), "
        "strengths (list of strings), improvements (list of strings)."
    )
    user_prompt = json.dumps(
        {
            "job_role": job_role,
            "experience_level": experience_level,
            "question": question_text,
            "candidate_answer": answer_text,
        },
        ensure_ascii=False,
    )
    resp = check_and_invoke_ai(
        user=user,
        feature="interview_answer_eval",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        json_mode=True,
        temperature=0.2,
    )
    data = resp.parsed_json or {}
    return {
        "technical_score": int(data.get("technical_score", 0)),
        "communication_score": int(data.get("communication_score", 0)),
        "clarity_score": int(data.get("clarity_score", 0)),
        "completeness_score": int(data.get("completeness_score", 0)),
        "problem_solving_score": int(data.get("problem_solving_score", 0)),
        "feedback_summary": str(data.get("feedback_summary", "")),
        "strengths": list(data.get("strengths", [])),
        "improvements": list(data.get("improvements", [])),
    }


def generate_final_interview_report(user, session, qa_summary: list) -> dict:
    """Synthesize a final interview report across all answered questions."""
    system_prompt = (
        "You are a hiring panel lead summarizing a completed mock interview. "
        "Return strict JSON with keys: overall_score (int 0-100), technical_score (int 0-100), "
        "communication_score (int 0-100), strengths (list of strings), weaknesses (list of strings), "
        "suggested_improvements (list of strings), recommended_practice_topics (list of strings)."
    )
    user_prompt = json.dumps(
        {
            "job_role": session.job_role,
            "experience_level": session.experience_level,
            "interview_type": session.interview_type,
            "difficulty": session.difficulty,
            "qa_summary": qa_summary,
        },
        ensure_ascii=False,
    )
    resp = check_and_invoke_ai(
        user=user,
        feature="interview_final_report",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        json_mode=True,
        temperature=0.2,
    )
    data = resp.parsed_json or {}
    return {
        "overall_score": int(data.get("overall_score", 0)),
        "technical_score": int(data.get("technical_score", 0)),
        "communication_score": int(data.get("communication_score", 0)),
        "strengths": list(data.get("strengths", [])),
        "weaknesses": list(data.get("weaknesses", [])),
        "suggested_improvements": list(data.get("suggested_improvements", [])),
        "recommended_practice_topics": list(data.get("recommended_practice_topics", [])),
    }
