from rest_framework import serializers

from apps.learning.models import CourseBookmark, Enrollment, LessonProgress

from .models import Course, CourseCategory, Lesson, Question, Quiz


class CourseCategorySerializer(serializers.ModelSerializer):
    courses_count = serializers.SerializerMethodField()

    class Meta:
        model = CourseCategory
        fields = ["id", "name", "slug", "icon", "description", "courses_count"]
        read_only_fields = ["id", "slug"]

    def get_courses_count(self, obj):
        return obj.courses.filter(is_published=True).count()


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "order", "prompt", "options", "explanation"]
        read_only_fields = ["id"]


class AdminQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "quiz", "order", "prompt", "options", "correct_option_index", "explanation"]
        read_only_fields = ["id"]


class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "course", "lesson", "title", "passing_score_pct", "questions"]
        read_only_fields = ["id"]


class LessonSerializer(serializers.ModelSerializer):
    is_completed = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id",
            "course",
            "order",
            "title",
            "description",
            "video_url",
            "duration_minutes",
            "content_markdown",
            "assignment_prompt",
            "is_free_preview",
            "is_completed",
        ]
        read_only_fields = ["id"]

    def get_is_completed(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return LessonProgress.objects.filter(
            enrollment__user=request.user,
            lesson=obj,
            is_completed=True,
        ).exists()


class CourseListSerializer(serializers.ModelSerializer):
    category_detail = CourseCategorySerializer(source="category", read_only=True)
    lessons_count = serializers.IntegerField(source="lessons.count", read_only=True)
    is_enrolled = serializers.SerializerMethodField()
    is_bookmarked = serializers.SerializerMethodField()
    progress_pct = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id",
            "category",
            "category_detail",
            "title",
            "slug",
            "description",
            "instructor_name",
            "instructor_title",
            "difficulty",
            "duration_minutes",
            "thumbnail_url",
            "learning_outcomes",
            "is_featured",
            "is_published",
            "lessons_count",
            "is_enrolled",
            "is_bookmarked",
            "progress_pct",
            "created_at",
        ]
        read_only_fields = ["id", "slug", "created_at"]

    def get_is_enrolled(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return Enrollment.objects.filter(user=request.user, course=obj).exists()

    def get_is_bookmarked(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return CourseBookmark.objects.filter(user=request.user, course=obj).exists()

    def get_progress_pct(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return 0
        enrollment = Enrollment.objects.filter(user=request.user, course=obj).first()
        return enrollment.progress_pct if enrollment else 0


class CourseDetailSerializer(CourseListSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    quizzes = QuizSerializer(many=True, read_only=True)

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ["lessons", "quizzes"]
