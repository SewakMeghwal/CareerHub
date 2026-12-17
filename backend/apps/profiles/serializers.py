from rest_framework import serializers

from .models import Education, UserProfile, UserSkill, WorkExperience


class UserSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSkill
        fields = ["id", "name", "proficiency", "years", "created_at"]
        read_only_fields = ["id", "created_at"]


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = [
            "id",
            "institution",
            "degree",
            "field_of_study",
            "start_year",
            "end_year",
            "is_current",
            "grade",
        ]
        read_only_fields = ["id"]


class WorkExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkExperience
        fields = [
            "id",
            "company_name",
            "job_title",
            "location",
            "start_date",
            "end_date",
            "is_current",
            "description",
        ]
        read_only_fields = ["id"]


class UserProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)
    skills = UserSkillSerializer(many=True, read_only=True)
    educations = EducationSerializer(many=True, read_only=True)
    experiences = WorkExperienceSerializer(many=True, read_only=True)
    profile_completion_pct = serializers.IntegerField(read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            "id",
            "email",
            "role",
            "full_name",
            "phone",
            "avatar",
            "headline",
            "bio",
            "location",
            "country",
            "currency",
            "experience_level",
            "years_of_experience",
            "preferred_job_role",
            "expected_salary",
            "career_interests",
            "linkedin_url",
            "github_url",
            "portfolio_url",
            "onboarding_completed",
            "profile_completion_pct",
            "skills",
            "educations",
            "experiences",
            "updated_at",
        ]
        read_only_fields = ["id", "email", "role", "updated_at"]

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        if "full_name" in validated_data and validated_data["full_name"]:
            instance.user.full_name = validated_data["full_name"]
            instance.user.save(update_fields=["full_name"])
        return instance


class BulkSkillsSerializer(serializers.Serializer):
    skills = serializers.ListField(
        child=serializers.CharField(max_length=80),
        allow_empty=False,
    )
    proficiency = serializers.ChoiceField(
        choices=UserSkill.Proficiency.choices,
        default=UserSkill.Proficiency.INTERMEDIATE,
    )
