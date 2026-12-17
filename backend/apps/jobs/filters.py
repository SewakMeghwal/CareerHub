import django_filters

from .models import Job


class JobFilter(django_filters.FilterSet):
    keyword = django_filters.CharFilter(method="filter_keyword")
    location = django_filters.CharFilter(field_name="location", lookup_expr="icontains")
    skill = django_filters.CharFilter(field_name="job_skills__name", lookup_expr="icontains")
    category = django_filters.UUIDFilter(field_name="category_id")
    company = django_filters.UUIDFilter(field_name="company_id")
    experience_min = django_filters.NumberFilter(field_name="experience_max", lookup_expr="gte")
    experience_max = django_filters.NumberFilter(field_name="experience_min", lookup_expr="lte")
    salary_min = django_filters.NumberFilter(field_name="salary_max", lookup_expr="gte")
    salary_max = django_filters.NumberFilter(field_name="salary_min", lookup_expr="lte")
    employment_type = django_filters.CharFilter(field_name="employment_type")
    work_mode = django_filters.CharFilter(field_name="work_mode")
    is_featured = django_filters.BooleanFilter(field_name="is_featured")

    class Meta:
        model = Job
        fields = [
            "employment_type",
            "work_mode",
            "is_featured",
            "category",
            "company",
        ]

    def filter_keyword(self, queryset, name, value):
        from django.db.models import Q

        return queryset.filter(
            Q(title__icontains=value)
            | Q(description__icontains=value)
            | Q(company__name__icontains=value)
            | Q(job_skills__name__icontains=value)
        ).distinct()
