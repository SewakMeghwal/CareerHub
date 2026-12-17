import json
from .quota import check_and_invoke_ai


def ask_career_assistant(user, message: str, history: list = None) -> dict:
    """AI Career Assistant grounded in the authenticated user's CareerHub profile."""
    profile = getattr(user, "profile", None)
    profile_ctx = {}
    if profile:
        profile_ctx = {
            "full_name": profile.full_name,
            "location": profile.location,
            "experience_level": profile.experience_level,
            "preferred_job_role": profile.preferred_job_role,
            "skills": list(profile.skills.values_list("name", flat=True)),
            "career_interests": profile.career_interests,
        }

    system_prompt = (
        "You are CareerHub AI, a practical, encouraging career advisor focused on the Indian and global tech job market. "
        "Give concise, actionable advice on career transitions, interview prep, learning roadmaps, and salary expectations (in INR). "
        "Return strict JSON with keys: reply (string), action_items (list of strings), suggested_topics (list of strings)."
    )
    user_prompt = json.dumps(
        {
            "user_profile": profile_ctx,
            "conversation_history": (history or [])[-6:],
            "question": message,
        },
        ensure_ascii=False,
    )
    resp = check_and_invoke_ai(
        user=user,
        feature="career_assistant",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        json_mode=True,
        temperature=0.4,
    )
    data = resp.parsed_json or {}
    return {
        "reply": str(data.get("reply", resp.text)),
        "action_items": list(data.get("action_items", [])),
        "suggested_topics": list(data.get("suggested_topics", [])),
    }
