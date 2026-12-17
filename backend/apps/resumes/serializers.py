from rest_framework import serializers

from .models import (
    Resume,
    ResumeAnalysis,
    ResumeEducation,
    ResumeExperience,
    ResumeProject,
    ResumeSkill,
    ResumeTemplate,
)


class ResumeTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeTemplate
        fields = ["id", "name", "slug", "description", "accent_color", "is_active"]


class ResumeExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeExperience
        fields = [
            "id",
            "order",
            "company_name",
            "job_title",
            "location",
            "start_date",
            "end_date",
            "is_current",
            "description",
        ]
        read_only_fields = ["id"]


class ResumeEducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeEducation
        fields = [
            "id",
            "order",
            "institution",
            "degree",
            "field_of_study",
            "start_year",
            "end_year",
            "grade",
        ]
        read_only_fields = ["id"]


class ResumeProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeProject
        fields = ["id", "order", "title", "tech_stack", "url", "description"]
        read_only_fields = ["id"]


class ResumeSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeSkill
        fields = ["id", "name", "category"]
        read_only_fields = ["id"]


class ResumeAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeAnalysis
        fields = [
            "id",
            "target_job_description",
            "ats_score",
            "missing_keywords",
            "suggestions",
            "improved_summary",
            "raw_feedback",
            "created_at",
        ]


class ResumeSerializer(serializers.ModelSerializer):
    template_detail = ResumeTemplateSerializer(source="template", read_only=True)
    experiences = ResumeExperienceSerializer(many=True, required=False)
    educations = ResumeEducationSerializer(many=True, required=False)
    projects = ResumeProjectSerializer(many=True, required=False)
    skills = ResumeSkillSerializer(many=True, required=False)
    analyses = ResumeAnalysisSerializer(many=True, read_only=True)

    class Meta:
        model = Resume
        fields = [
            "id",
            "title",
            "template",
            "template_detail",
            "full_name",
            "email",
            "phone",
            "location",
            "headline",
            "summary",
            "linkedin_url",
            "github_url",
            "portfolio_url",
            "certifications",
            "achievements",
            "languages",
            "is_primary",
            "experiences",
            "educations",
            "projects",
            "skills",
            "analyses",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def _replace_children(self, resume, experiences, educations, projects, skills):
        if experiences is not None:
            resume.experiences.all().delete()
            for idx, item in enumerate(experiences, start=1):
                ResumeExperience.objects.create(resume=resume, order=item.get("order", idx), **{k: v for k, v in item.items() if k != "order"})
        if educations is not None:
            resume.educations.all().delete()
            for idx, item in enumerate(educations, start=1):
                ResumeEducation.objects.create(resume=resume, order=item.get("order", idx), **{k: v for k, v in item.items() if k != "order"})
        if projects is not None:
            resume.projects.all().delete()
            for idx, item in enumerate(projects, start=1):
                ResumeProject.objects.create(resume=resume, order=item.get("order", idx), **{k: v for k, v in item.items() if k != "order"})
        if skills is not None:
            resume.skills.all().delete()
            for item in skills:
                ResumeSkill.objects.create(resume=resume, **item)

    def create(self, validated_data):
        experiences = validated_data.pop("experiences", [])
        educations = validated_data.pop("educations", [])
        projects = validated_data.pop("projects", [])
        skills = validated_data.pop("skills", [])
        resume = Resume.objects.create(**validated_data)
        self._replace_children(resume, experiences, educations, projects, skills)
        return resume

    def update(self, instance, validated_data):
        experiences = validated_data.pop("experiences", None)
        educations = validated_data.pop("educations", None)
        projects = validated_data.pop("projects", None)
        skills = validated_data.pop("skills", None)
        instance = super().update(instance, validated_data)
        self._replace_children(instance, experiences, educations, projects, skills)
        return instance
