from rest_framework import generics, permissions, status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Education, UserProfile, UserSkill, WorkExperience
from .serializers import (
    BulkSkillsSerializer,
    EducationSerializer,
    UserProfileSerializer,
    UserSkillSerializer,
    WorkExperienceSerializer,
)


class MyProfileView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's profile."""

    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_object(self):
        profile, _ = UserProfile.objects.prefetch_related(
            "skills", "educations", "experiences"
        ).get_or_create(user=self.request.user)
        return profile


class ProfileSkillsView(APIView):
    """List or add/replace skills for the authenticated user."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        serializer = UserSkillSerializer(profile.skills.all(), many=True)
        return Response(serializer.data)

    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        # Support either single skill payload or bulk list of skill names
        if "skills" in request.data:
            bulk = BulkSkillsSerializer(data=request.data)
            bulk.is_valid(raise_exception=True)
            proficiency = bulk.validated_data["proficiency"]
            created = []
            for raw_name in bulk.validated_data["skills"]:
                name = raw_name.strip()
                if not name:
                    continue
                skill, _ = UserSkill.objects.update_or_create(
                    profile=profile,
                    name=name,
                    defaults={"proficiency": proficiency},
                )
                created.append(skill)
            return Response(UserSkillSerializer(created, many=True).data, status=status.HTTP_201_CREATED)

        serializer = UserSkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        skill, _ = UserSkill.objects.update_or_create(
            profile=profile,
            name=serializer.validated_data["name"].strip(),
            defaults={
                "proficiency": serializer.validated_data.get("proficiency", UserSkill.Proficiency.INTERMEDIATE),
                "years": serializer.validated_data.get("years", 0),
            },
        )
        return Response(UserSkillSerializer(skill).data, status=status.HTTP_201_CREATED)


class SkillDetailView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserSkill.objects.filter(profile__user=self.request.user)


class EducationViewSet(viewsets.ModelViewSet):
    serializer_class = EducationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Education.objects.filter(profile__user=self.request.user)

    def perform_create(self, serializer):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class WorkExperienceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkExperienceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WorkExperience.objects.filter(profile__user=self.request.user)

    def perform_create(self, serializer):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)
