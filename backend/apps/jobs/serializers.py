from rest_framework import serializers

from .models import Company, Job, JobCategory, JobSkill, SavedJob


class CompanySerializer(serializers.ModelSerializer):
    jobs_count = serializers.IntegerField(source="jobs.count", read_only=True)

    class Meta:
        model = Company
        fields = [
            "id",
            "owner",
            "name",
            "slug",
            "logo",
            "logo_url",
            "industry",
            "company_size",
            "website",
            "location",
            "country",
            "description",
            "is_verified",
            "jobs_count",
            "created_at",
        ]
        read_only_fields = ["id", "owner", "slug", "is_verified", "created_at"]


class JobCategorySerializer(serializers.ModelSerializer):
    jobs_count = serializers.SerializerMethodField()

    class Meta:
        model = JobCategory
        fields = ["id", "name", "slug", "icon", "description", "jobs_count"]
        read_only_fields = ["id", "slug"]

    def get_jobs_count(self, obj):
        return obj.jobs.filter(is_published=True).count()


class JobSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobSkill
        fields = ["id", "name", "is_required"]


class JobSerializer(serializers.ModelSerializer):
    company_detail = CompanySerializer(source="company", read_only=True)
    category_detail = JobCategorySerializer(source="category", read_only=True)
    skills = serializers.ListField(
        child=serializers.CharField(max_length=80),
        write_only=True,
        required=False,
    )
    job_skills = JobSkillSerializer(many=True, read_only=True)
    is_saved = serializers.SerializerMethodField()
    has_applied = serializers.SerializerMethodField()
    applications_count = serializers.IntegerField(source="applications.count", read_only=True)

    class Meta:
        model = Job
        fields = [
            "id",
            "company",
            "company_detail",
            "category",
            "category_detail",
            "posted_by",
            "title",
            "slug",
            "description",
            "responsibilities",
            "requirements",
            "benefits",
            "salary_min",
            "salary_max",
            "currency",
            "experience_min",
            "experience_max",
            "employment_type",
            "work_mode",
            "location",
            "country",
            "application_deadline",
            "is_featured",
            "is_published",
            "views_count",
            "skills",
            "job_skills",
            "is_saved",
            "has_applied",
            "applications_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "posted_by", "slug", "views_count", "created_at", "updated_at"]

    def get_is_saved(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return SavedJob.objects.filter(user=request.user, job=obj).exists()

    def get_has_applied(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return obj.applications.filter(applicant=request.user).exists()

    def validate_company(self, company):
        request = self.context.get("request")
        if request and request.user.role != "admin" and company.owner != request.user:
            raise serializers.ValidationError("You can only post jobs for your own company.")
        return company

    def _sync_skills(self, job, skills_list):
        if skills_list is None:
            return
        job.job_skills.all().delete()
        seen = set()
        for raw_name in skills_list:
            name = raw_name.strip()
            if name and name.lower() not in seen:
                seen.add(name.lower())
                JobSkill.objects.create(job=job, name=name, is_required=True)

    def create(self, validated_data):
        skills = validated_data.pop("skills", [])
        job = super().create(validated_data)
        self._sync_skills(job, skills)
        return job

    def update(self, instance, validated_data):
        skills = validated_data.pop("skills", None)
        job = super().update(instance, validated_data)
        self._sync_skills(job, skills)
        return job


class SavedJobSerializer(serializers.ModelSerializer):
    job_detail = JobSerializer(source="job", read_only=True)

    class Meta:
        model = SavedJob
        fields = ["id", "job", "job_detail", "created_at"]
        read_only_fields = ["id", "created_at"]
