import json
from .quota import check_and_invoke_ai


def analyze_resume_with_ai(user, resume_payload: dict, job_description: str = "") -> dict:
    """Analyze a resume (optionally against a JD) and return ATS score, missing keywords, and improvements."""
    system_prompt = (
        "You are an expert ATS resume reviewer and technical career coach for the Indian and global job market. "
        "Return strict JSON with keys: ats_score (integer 0-100), missing_keywords (list of strings), "
        "suggestions (list of strings), improved_summary (string), section_feedback (object)."
    )
    user_prompt = json.dumps(
        {
            "resume": resume_payload,
            "target_job_description": job_description,
        },
        ensure_ascii=False,
        default=str,
    )
    resp = check_and_invoke_ai(
        user=user,
        feature="resume_analyze",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        json_mode=True,
        temperature=0.2,
    )
    data = resp.parsed_json or {}
    return {
        "ats_score": int(data.get("ats_score", 0)),
        "missing_keywords": list(data.get("missing_keywords", [])),
        "suggestions": list(data.get("suggestions", [])),
        "improved_summary": str(data.get("improved_summary", "")),
        "section_feedback": data.get("section_feedback", {}),
    }


def rewrite_resume_section_with_ai(user, section_type: str, content: str, target_role: str = "") -> dict:
    """Improve summary, experience bullets, or suggest skills for a resume."""
    system_prompt = (
        "You are a senior resume writer. Improve the provided resume text with quantified impact and ATS-friendly phrasing. "
        "Return strict JSON with keys: improved_text (string), suggested_bullets (list of strings), suggested_skills (list of strings)."
    )
    user_prompt = json.dumps(
        {
            "section_type": section_type,
            "target_role": target_role,
            "content": content,
        },
        ensure_ascii=False,
    )
    resp = check_and_invoke_ai(
        user=user,
        feature="resume_rewrite",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        json_mode=True,
        temperature=0.4,
    )
    data = resp.parsed_json or {}
    return {
        "improved_text": str(data.get("improved_text", "")),
        "suggested_bullets": list(data.get("suggested_bullets", [])),
        "suggested_skills": list(data.get("suggested_skills", [])),
    }
