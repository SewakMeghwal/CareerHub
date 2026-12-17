from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import CustomUser
from apps.coding.models import CodingQuestion, CodingTestCase, CodingTopic
from apps.courses.models import Course, CourseCategory, Lesson, Question, Quiz
from apps.interviews.models import InterviewBankQuestion
from apps.jobs.models import Company, Job, JobCategory, JobSkill
from apps.profiles.models import Education, UserProfile, UserSkill
from apps.resumes.models import Resume, ResumeEducation, ResumeExperience, ResumeSkill, ResumeTemplate


class Command(BaseCommand):
    help = "Seed CareerHub with realistic Indian-market demo data and development accounts."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding CareerHub database...")

        # 1. Demo Users
        seeker, _ = CustomUser.objects.get_or_create(
            email="seeker@careerhub.in",
            defaults={
                "full_name": "Aarav Sharma",
                "role": CustomUser.Role.JOB_SEEKER,
                "is_email_verified": True,
            },
        )
        if not seeker.has_usable_password():
            seeker.set_password("CareerHub@123")
            seeker.save()

        recruiter, _ = CustomUser.objects.get_or_create(
            email="recruiter@careerhub.in",
            defaults={
                "full_name": "Priya Nair",
                "role": CustomUser.Role.RECRUITER,
                "is_email_verified": True,
            },
        )
        if not recruiter.has_usable_password():
            recruiter.set_password("CareerHub@123")
            recruiter.save()

        admin_user, _ = CustomUser.objects.get_or_create(
            email="admin@careerhub.in",
            defaults={
                "full_name": "Vikram Mehta",
                "role": CustomUser.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "is_email_verified": True,
            },
        )
        if not admin_user.has_usable_password():
            admin_user.set_password("CareerHub@123")
            admin_user.save()

        # Enrich seeker profile
        profile, _ = UserProfile.objects.get_or_create(user=seeker)
        profile.full_name = "Aarav Sharma"
        profile.phone = "+91 9876543210"
        profile.location = "Bengaluru, Karnataka"
        profile.headline = "Full-Stack & Android Developer (Kotlin, Django, React)"
        profile.preferred_job_role = "Backend / Android Engineer"
        profile.expected_salary = 1200000
        profile.experience_level = UserProfile.ExperienceLevel.JUNIOR
        profile.years_of_experience = 1.5
        profile.career_interests = ["Backend Engineering", "Android Development", "System Design"]
        profile.onboarding_completed = True
        profile.save()

        for skill_name in ["Python", "Django", "Kotlin", "Jetpack Compose", "PostgreSQL", "React"]:
            UserSkill.objects.get_or_create(
                profile=profile,
                name=skill_name,
                defaults={"proficiency": UserSkill.Proficiency.INTERMEDIATE, "years": 1.5},
            )
        if not profile.educations.exists():
            Education.objects.create(
                profile=profile,
                institution="NIT Surathkal",
                degree="B.Tech",
                field_of_study="Computer Science & Engineering",
                start_year=2020,
                end_year=2024,
                grade="8.7 CGPA",
            )

        # 2. Job Categories & Companies & Jobs
        cat_names = [
            ("Backend Engineering", "server"),
            ("Android & Mobile", "smartphone"),
            ("Frontend & React", "layout"),
            ("Data & AI/ML", "cpu"),
            ("Cloud & DevOps", "cloud"),
        ]
        categories = {}
        for name, icon in cat_names:
            cat, _ = JobCategory.objects.get_or_create(name=name, defaults={"icon": icon})
            categories[name] = cat

        companies_data = [
            ("FinPulse Technologies", "FinTech", "Bengaluru, Karnataka", "200-500", True),
            ("CloudKart India", "E-Commerce", "Hyderabad, Telangana", "500-1000", True),
            ("NexaAI Labs", "Artificial Intelligence", "Pune, Maharashtra", "50-200", True),
        ]
        companies = []
        for name, industry, loc, size, verified in companies_data:
            comp, _ = Company.objects.get_or_create(
                name=name,
                defaults={
                    "owner": recruiter,
                    "industry": industry,
                    "location": loc,
                    "company_size": size,
                    "is_verified": verified,
                    "description": f"{name} is a fast-growing {industry} company building modern products in India.",
                },
            )
            companies.append(comp)

        jobs_data = [
            (
                "Python / Django Backend Engineer",
                companies[0],
                "Backend Engineering",
                900000,
                1600000,
                1,
                4,
                "full_time",
                "hybrid",
                "Bengaluru, Karnataka",
                True,
                ["Python", "Django", "PostgreSQL", "Redis", "DRF"],
            ),
            (
                "Android Developer (Kotlin & Jetpack Compose)",
                companies[1],
                "Android & Mobile",
                1000000,
                1800000,
                1,
                4,
                "full_time",
                "remote",
                "Remote (India)",
                True,
                ["Kotlin", "Jetpack Compose", "Hilt", "Retrofit", "Coroutines"],
            ),
            (
                "Frontend React + TypeScript Engineer",
                companies[1],
                "Frontend & React",
                800000,
                1500000,
                1,
                3,
                "full_time",
                "hybrid",
                "Hyderabad, Telangana",
                False,
                ["React", "TypeScript", "Tailwind CSS", "REST API"],
            ),
            (
                "AI / ML Engineer (LLM & Python)",
                companies[2],
                "Data & AI/ML",
                1400000,
                2400000,
                2,
                5,
                "full_time",
                "onsite",
                "Pune, Maharashtra",
                True,
                ["Python", "Machine Learning", "LLMs", "FastAPI", "PostgreSQL"],
            ),
            (
                "Software Engineering Intern (Backend)",
                companies[0],
                "Backend Engineering",
                360000,
                480000,
                0,
                1,
                "internship",
                "hybrid",
                "Bengaluru, Karnataka",
                False,
                ["Python", "SQL", "Git"],
            ),
        ]
        for title, comp, cat_key, s_min, s_max, e_min, e_max, emp, mode, loc, feat, skills in jobs_data:
            job, created = Job.objects.get_or_create(
                title=title,
                company=comp,
                defaults={
                    "category": categories[cat_key],
                    "posted_by": recruiter,
                    "description": f"Join {comp.name} as a {title} to build scalable, high-impact systems.",
                    "responsibilities": [
                        "Design and ship production features end-to-end",
                        "Collaborate with cross-functional product and design teams",
                        "Write clean, well-tested, maintainable code",
                    ],
                    "requirements": [
                        f"{e_min}+ years of hands-on experience",
                        "Strong computer science fundamentals",
                    ],
                    "benefits": ["Health Insurance", "Flexible Work Hours", "Learning Budget"],
                    "salary_min": s_min,
                    "salary_max": s_max,
                    "experience_min": e_min,
                    "experience_max": e_max,
                    "employment_type": emp,
                    "work_mode": mode,
                    "location": loc,
                    "is_featured": feat,
                    "is_published": True,
                },
            )
            if created:
                for sk in skills:
                    JobSkill.objects.get_or_create(job=job, name=sk)

        # 3. Courses & Lessons & Quizzes
        course_cats = ["Python", "Django", "Android Development", "React", "SQL", "Data Structures"]
        c_cat_map = {}
        for cname in course_cats:
            cc, _ = CourseCategory.objects.get_or_create(name=cname)
            c_cat_map[cname] = cc

        courses_seed = [
            ("Django REST Framework Mastery", "Django", "Rohan Kulkarni", "intermediate", 180, True),
            ("Modern Android with Jetpack Compose", "Android Development", "Ananya Verma", "beginner", 240, True),
            ("Data Structures & Algorithms in Python", "Data Structures", "Siddharth Rao", "intermediate", 300, True),
            ("PostgreSQL & Query Optimization", "SQL", "Meera Iyer", "beginner", 120, False),
        ]
        for title, cat_name, instr, diff, dur, feat in courses_seed:
            course, created = Course.objects.get_or_create(
                title=title,
                defaults={
                    "category": c_cat_map[cat_name],
                    "description": f"Comprehensive hands-on course on {title} tailored for industry interviews and production engineering.",
                    "instructor_name": instr,
                    "instructor_title": "Staff Engineer",
                    "difficulty": diff,
                    "duration_minutes": dur,
                    "learning_outcomes": [
                        f"Master core {cat_name} patterns",
                        "Build production-ready projects",
                    ],
                    "is_featured": feat,
                    "is_published": True,
                },
            )
            if created:
                Lesson.objects.create(
                    course=course,
                    order=1,
                    title=f"Introduction to {cat_name}",
                    description="Core concepts and environment setup.",
                    duration_minutes=15,
                    content_markdown=f"# Welcome to {title}\n\nLet's get started with the fundamentals.",
                    is_free_preview=True,
                )
                Lesson.objects.create(
                    course=course,
                    order=2,
                    title="Architecture & Best Practices",
                    description="Production patterns and real-world examples.",
                    duration_minutes=25,
                    content_markdown="## Best Practices\n\nFocus on modularity, testing, and clean abstractions.",
                )
                quiz = Quiz.objects.create(course=course, title=f"{cat_name} Fundamentals Quiz", passing_score_pct=70)
                Question.objects.create(
                    quiz=quiz,
                    order=1,
                    prompt=f"Which principle is most important when designing {cat_name} applications?",
                    options=[
                        "Modularity and separation of concerns",
                        "Putting all logic in a single file",
                        "Ignoring error handling",
                        "Hardcoding credentials",
                    ],
                    correct_option_index=0,
                    explanation="Modularity and separation of concerns keep systems maintainable and testable.",
                )

        # 4. Interview Question Bank
        bank_seed = [
            ("Python Interview", "medium", "Explain the difference between a list, tuple, and set in Python, and when to use each.", ["mutability", "hashing", "performance"]),
            ("Django Interview", "medium", "How does Django's ORM prevent SQL injection, and how do select_related and prefetch_related differ?", ["ORM", "N+1 query", "joins"]),
            ("Android Interview", "medium", "Explain the lifecycle of a ViewModel in Jetpack Compose and how StateFlow integrates with collectAsState.", ["lifecycle", "StateFlow", "recomposition"]),
            ("HR Interview", "easy", "Tell me about a challenging technical problem you solved and what you learned from it.", ["STAR method", "ownership", "impact"]),
            ("System Design", "hard", "Design a URL shortener service handling 10,000 requests per second with analytics.", ["hashing", "caching", "database sharding"]),
            ("SQL Interview", "medium", "What is the difference between INNER JOIN, LEFT JOIN, and window functions like ROW_NUMBER()?", ["joins", "window functions"]),
        ]
        for cat, diff, qtext, topics in bank_seed:
            InterviewBankQuestion.objects.get_or_create(
                category=cat,
                question_text=qtext,
                defaults={"difficulty": diff, "expected_topics": topics, "is_active": True},
            )

        # 5. Resume Templates & Sample Resume
        templates_seed = [
            ("Modern Indigo", "modern-indigo", "#4F46E5", "Clean startup-ready layout with Indigo accents."),
            ("Executive Navy", "executive-navy", "#101828", "Classic high-contrast executive layout."),
            ("Minimalist Violet", "minimalist-violet", "#7C3AED", "Contemporary minimalist layout."),
        ]
        default_tpl = None
        for name, slug, color, desc in templates_seed:
            tpl, _ = ResumeTemplate.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "accent_color": color, "description": desc},
            )
            if slug == "modern-indigo":
                default_tpl = tpl

        if not Resume.objects.filter(user=seeker).exists():
            res = Resume.objects.create(
                user=seeker,
                title="Aarav Sharma - Backend & Android Resume",
                template=default_tpl,
                full_name="Aarav Sharma",
                email="seeker@careerhub.in",
                phone="+91 9876543210",
                location="Bengaluru, Karnataka",
                headline="Full-Stack & Android Engineer",
                summary="Software engineer experienced in building Django REST APIs and Jetpack Compose Android applications.",
                is_primary=True,
            )
            ResumeExperience.objects.create(
                resume=res,
                company_name="FinPulse Technologies",
                job_title="Software Engineer Intern",
                location="Bengaluru",
                start_date="Jan 2024",
                end_date="Jun 2024",
                description="Built REST APIs in Django and improved PostgreSQL query latency by 35%.",
            )
            ResumeEducation.objects.create(
                resume=res,
                institution="NIT Surathkal",
                degree="B.Tech",
                field_of_study="Computer Science",
                start_year="2020",
                end_year="2024",
                grade="8.7 CGPA",
            )
            for sk in ["Python", "Django", "Kotlin", "Jetpack Compose", "PostgreSQL"]:
                ResumeSkill.objects.create(resume=res, name=sk)

        # 6. Coding Topics & Questions
        arrays_topic, _ = CodingTopic.objects.get_or_create(name="Arrays & Hashing")
        sql_topic, _ = CodingTopic.objects.get_or_create(name="SQL Queries")

        two_sum, ts_created = CodingQuestion.objects.get_or_create(
            title="Two Sum",
            defaults={
                "topic": arrays_topic,
                "question_type": CodingQuestion.QuestionType.CODING,
                "language_category": "Python",
                "difficulty": CodingQuestion.Difficulty.EASY,
                "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
                "input_format": "First line: space-separated integers. Second line: target integer.",
                "output_format": "Two space-separated 0-based indices.",
                "constraints": "2 <= len(nums) <= 10^4",
                "example_input": "2 7 11 15\n9",
                "example_output": "0 1",
                "starter_code": {"python": "def solve():\n    pass\n"},
                "points": 20,
            },
        )
        if ts_created:
            CodingTestCase.objects.create(
                question=two_sum,
                input_data="2 7 11 15\n9",
                expected_output="0 1",
                is_sample=True,
                order=1,
            )

        CodingQuestion.objects.get_or_create(
            title="Python Dictionary Lookup Complexity",
            defaults={
                "topic": arrays_topic,
                "question_type": CodingQuestion.QuestionType.MCQ,
                "language_category": "Python",
                "difficulty": CodingQuestion.Difficulty.EASY,
                "description": "What is the average time complexity of looking up a key in a Python dict?",
                "mcq_options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
                "mcq_correct_index": 0,
                "explanation": "Python dictionaries are implemented as hash tables, giving O(1) average lookup.",
                "points": 10,
            },
        )

        CodingQuestion.objects.get_or_create(
            title="SQL GROUP BY vs HAVING",
            defaults={
                "topic": sql_topic,
                "question_type": CodingQuestion.QuestionType.MCQ,
                "language_category": "SQL",
                "difficulty": CodingQuestion.Difficulty.MEDIUM,
                "description": "Which SQL clause is used to filter aggregated groups after GROUP BY?",
                "mcq_options": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
                "mcq_correct_index": 1,
                "explanation": "WHERE filters rows before grouping; HAVING filters groups after aggregation.",
                "points": 15,
            },
        )

        self.stdout.write(self.style.SUCCESS("CareerHub seed data created successfully!"))
