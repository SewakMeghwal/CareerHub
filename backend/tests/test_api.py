import os
os.environ.setdefault("USE_SQLITE", "True")

from unittest.mock import patch
import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.accounts.models import CustomUser
from apps.ai_services.providers.base import AIResponse
from apps.coding.models import CodingQuestion
from apps.courses.models import Course
from apps.jobs.models import Job


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def seeded_db(db):
    call_command("seed_careerhub")
    return {
        "seeker": CustomUser.objects.get(email="seeker@careerhub.in"),
        "recruiter": CustomUser.objects.get(email="recruiter@careerhub.in"),
        "admin": CustomUser.objects.get(email="admin@careerhub.in"),
    }


def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.mark.django_db
def test_health_and_swagger_schema(api_client):
    assert api_client.get("/health/").status_code == 200
    assert api_client.get("/api/schema/").status_code == 200


@pytest.mark.django_db
def test_register_login_and_me(api_client):
    reg = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "newuser@careerhub.in",
            "password": "StrongPassword@123",
            "full_name": "New User",
            "role": "job_seeker",
        },
        format="json",
    )
    assert reg.status_code == 201
    assert "tokens" in reg.data
    assert reg.data["user"]["role"] == "job_seeker"

    login = api_client.post(
        "/api/v1/auth/login/",
        {"email": "newuser@careerhub.in", "password": "StrongPassword@123"},
        format="json",
    )
    assert login.status_code == 200
    access = login.data["tokens"]["access"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    me = api_client.get("/api/v1/auth/me/")
    assert me.status_code == 200
    assert me.data["email"] == "newuser@careerhub.in"


@pytest.mark.django_db
def test_job_portal_apply_save_and_recruiter_status_update(seeded_db):
    seeker = seeded_db["seeker"]
    recruiter = seeded_db["recruiter"]
    job = Job.objects.first()

    s_client = auth_client(seeker)
    # Save & unsave
    save_res = s_client.post(f"/api/v1/jobs/{job.id}/save/")
    assert save_res.status_code == 201
    assert save_res.data["saved"] is True

    # Apply
    apply_res = s_client.post(
        f"/api/v1/jobs/{job.id}/apply/",
        {"cover_letter": "Excited to contribute!"},
        format="json",
    )
    assert apply_res.status_code == 201
    app_id = apply_res.data["id"]

    # Job seeker cannot update application status
    forbidden = s_client.patch(
        f"/api/v1/applications/{app_id}/status/",
        {"status": "shortlisted"},
        format="json",
    )
    assert forbidden.status_code == 403

    # Recruiter can shortlist
    r_client = auth_client(recruiter)
    ok = r_client.patch(
        f"/api/v1/applications/{app_id}/status/",
        {"status": "shortlisted", "recruiter_notes": "Strong profile"},
        format="json",
    )
    assert ok.status_code == 200
    assert ok.data["status"] == "shortlisted"


@pytest.mark.django_db
def test_admin_permissions_enforced(seeded_db):
    seeker_client = auth_client(seeded_db["seeker"])
    recruiter_client = auth_client(seeded_db["recruiter"])
    admin_client = auth_client(seeded_db["admin"])

    assert seeker_client.get("/api/v1/analytics/admin/").status_code == 403
    assert recruiter_client.get("/api/v1/analytics/admin/").status_code == 403
    res = admin_client.get("/api/v1/analytics/admin/")
    assert res.status_code == 200
    assert res.data["totals"]["users"] >= 3


@pytest.mark.django_db
def test_learning_enroll_complete_and_certificate_pdf(seeded_db):
    s_client = auth_client(seeded_db["seeker"])
    course = Course.objects.first()

    enroll = s_client.post(f"/api/v1/courses/{course.id}/enroll/")
    assert enroll.status_code in (200, 201)

    cert_id = None
    for lesson in course.lessons.all():
        comp = s_client.post(f"/api/v1/learning/lessons/{lesson.id}/complete/")
        assert comp.status_code == 200
        cert_id = comp.data.get("certificate_id")

    assert cert_id is not None
    pdf_res = s_client.get(f"/api/v1/learning/certificates/{cert_id}/download/")
    assert pdf_res.status_code == 200
    assert pdf_res["Content-Type"] == "application/pdf"
    assert pdf_res.content[:4] == b"%PDF"


@pytest.mark.django_db
def test_resume_pdf_and_ai_mock(seeded_db):
    s_client = auth_client(seeded_db["seeker"])
    resumes = s_client.get("/api/v1/resumes/").data["results"]
    assert len(resumes) >= 1
    resume_id = resumes[0]["id"]

    pdf_res = s_client.get(f"/api/v1/resumes/{resume_id}/download/")
    assert pdf_res.status_code == 200
    assert pdf_res.content[:4] == b"%PDF"

    # Without AI_API_KEY, returns 503 ai_configured=False
    unconf = s_client.post(f"/api/v1/resumes/{resume_id}/analyze/", {}, format="json")
    assert unconf.status_code == 503
    assert unconf.data["ai_configured"] is False

    # With mocked AI provider
    mock_ai = AIResponse(
        text="{}",
        parsed_json={
            "ats_score": 88,
            "missing_keywords": ["Docker"],
            "suggestions": ["Add metrics"],
            "improved_summary": "Senior engineer",
            "section_feedback": {},
        },
        total_tokens=120,
        provider="openai_compatible",
        model="gpt-4o-mini",
    )
    with patch("apps.resumes.views.analyze_resume_with_ai", return_value=mock_ai.parsed_json):
        ok = s_client.post(f"/api/v1/resumes/{resume_id}/analyze/", {"job_description": "Django"}, format="json")
        assert ok.status_code == 200
        assert ok.data["analysis"]["ats_score"] == 88


@pytest.mark.django_db
def test_interview_session_and_coding_practice(seeded_db):
    s_client = auth_client(seeded_db["seeker"])

    # Start interview from curated bank
    start = s_client.post(
        "/api/v1/interviews/start/",
        {
            "job_role": "Backend Developer",
            "experience_level": "junior",
            "interview_type": "Python",
            "difficulty": "medium",
            "question_count": 2,
        },
        format="json",
    )
    assert start.status_code == 201
    session_id = start.data["id"]
    q_id = start.data["questions"][0]["id"]

    ans = s_client.post(
        f"/api/v1/interviews/{session_id}/answer/",
        {"question_id": q_id, "answer_text": "Lists are mutable, tuples are immutable."},
        format="json",
    )
    assert ans.status_code == 200

    fin = s_client.post(f"/api/v1/interviews/{session_id}/finish/")
    assert fin.status_code == 200

    # Coding MCQ submission
    mcq = CodingQuestion.objects.filter(question_type="mcq").first()
    sub = s_client.post(
        "/api/v1/coding/submissions/",
        {"question": str(mcq.id), "selected_option": mcq.mcq_correct_index},
        format="json",
    )
    assert sub.status_code == 201
    assert sub.data["status"] == "accepted"

    # Dashboard
    dash = s_client.get("/api/v1/analytics/dashboard/")
    assert dash.status_code == 200
    assert "stats" in dash.data
