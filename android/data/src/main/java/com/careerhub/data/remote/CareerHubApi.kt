package com.careerhub.data.remote

import com.google.gson.annotations.SerializedName
import okhttp3.ResponseBody
import retrofit2.http.*

data class PaginatedResponse<T>(
    val count: Int = 0,
    val results: List<T> = emptyList(),
)

data class TokensDto(val access: String, val refresh: String)

data class UserDto(
    val id: String,
    val email: String,
    @SerializedName("full_name") val fullName: String = "",
    val role: String = "job_seeker",
    @SerializedName("is_email_verified") val isEmailVerified: Boolean = false,
    @SerializedName("profile_completion") val profileCompletion: Int = 0,
    @SerializedName("onboarding_completed") val onboardingCompleted: Boolean = false,
)

data class AuthResponseDto(val user: UserDto, val tokens: TokensDto)

data class UserProfileDto(
    val id: String,
    val email: String,
    @SerializedName("full_name") val fullName: String = "",
    val phone: String = "",
    val location: String = "",
    val headline: String = "",
    val bio: String = "",
    @SerializedName("preferred_job_role") val preferredJobRole: String = "",
    @SerializedName("expected_salary") val expectedSalary: Int? = null,
    @SerializedName("experience_level") val experienceLevel: String = "fresher",
    @SerializedName("linkedin_url") val linkedinUrl: String = "",
    @SerializedName("github_url") val githubUrl: String = "",
    @SerializedName("portfolio_url") val portfolioUrl: String = "",
    @SerializedName("career_interests") val careerInterests: List<String> = emptyList(),
    val skills: List<SkillDto> = emptyList(),
    @SerializedName("profile_completion_pct") val profileCompletionPct: Int = 0,
    @SerializedName("onboarding_completed") val onboardingCompleted: Boolean = false,
)

data class SkillDto(val id: String = "", val name: String)

data class CompanyDto(
    val id: String,
    val name: String,
    @SerializedName("logo_url") val logoUrl: String? = null,
    val industry: String = "",
    val location: String = "",
)

data class JobSkillDto(val name: String)

data class JobDto(
    val id: String,
    val title: String,
    @SerializedName("company_detail") val companyDetail: CompanyDto? = null,
    val location: String = "",
    @SerializedName("salary_min") val salaryMin: Int? = null,
    @SerializedName("salary_max") val salaryMax: Int? = null,
    @SerializedName("experience_min") val experienceMin: Int = 0,
    @SerializedName("experience_max") val experienceMax: Int = 5,
    @SerializedName("employment_type") val employmentType: String = "full_time",
    @SerializedName("work_mode") val workMode: String = "hybrid",
    val description: String = "",
    val responsibilities: List<String> = emptyList(),
    val requirements: List<String> = emptyList(),
    val benefits: List<String> = emptyList(),
    @SerializedName("job_skills") val jobSkills: List<JobSkillDto> = emptyList(),
    @SerializedName("application_deadline") val deadline: String? = null,
    @SerializedName("is_featured") val isFeatured: Boolean = false,
    @SerializedName("is_saved") val isSaved: Boolean = false,
    @SerializedName("has_applied") val hasApplied: Boolean = false,
)

data class JobApplicationDto(
    val id: String,
    @SerializedName("job_detail") val jobDetail: JobDto? = null,
    val status: String = "applied",
    @SerializedName("created_at") val createdAt: String = "",
    @SerializedName("interview_scheduled_at") val interviewScheduledAt: String? = null,
    @SerializedName("interview_meeting_link") val interviewMeetingLink: String? = null,
)

data class LessonDto(
    val id: String,
    val order: Int = 1,
    val title: String,
    val description: String = "",
    @SerializedName("video_url") val videoUrl: String = "",
    @SerializedName("duration_minutes") val durationMinutes: Int = 10,
    @SerializedName("content_markdown") val contentMarkdown: String = "",
    @SerializedName("is_completed") val isCompleted: Boolean = false,
)

data class CourseCategoryDto(val name: String = "")

data class CourseDto(
    val id: String,
    val title: String,
    @SerializedName("category_detail") val categoryDetail: CourseCategoryDto? = null,
    @SerializedName("instructor_name") val instructorName: String = "",
    val difficulty: String = "beginner",
    @SerializedName("duration_minutes") val durationMinutes: Int = 60,
    val description: String = "",
    @SerializedName("thumbnail_url") val thumbnailUrl: String = "",
    @SerializedName("lessons_count") val lessonsCount: Int = 0,
    @SerializedName("is_enrolled") val isEnrolled: Boolean = false,
    @SerializedName("is_bookmarked") val isBookmarked: Boolean = false,
    @SerializedName("progress_pct") val progressPct: Int = 0,
    val lessons: List<LessonDto> = emptyList(),
)

data class InterviewFeedbackDto(
    @SerializedName("ai_configured") val aiConfigured: Boolean = false,
    @SerializedName("technical_score") val technicalScore: Int? = null,
    @SerializedName("communication_score") val communicationScore: Int? = null,
    @SerializedName("clarity_score") val clarityScore: Int? = null,
    @SerializedName("completeness_score") val completenessScore: Int? = null,
    @SerializedName("problem_solving_score") val problemSolvingScore: Int? = null,
    @SerializedName("feedback_summary") val feedbackSummary: String = "",
    val strengths: List<String> = emptyList(),
    val improvements: List<String> = emptyList(),
)

data class InterviewQuestionDto(
    val id: String,
    val order: Int,
    val category: String,
    @SerializedName("question_text") val questionText: String,
)

data class InterviewReportDto(
    @SerializedName("ai_configured") val aiConfigured: Boolean = false,
    @SerializedName("overall_score") val overallScore: Int? = null,
    @SerializedName("technical_score") val technicalScore: Int? = null,
    @SerializedName("communication_score") val communicationScore: Int? = null,
    val strengths: List<String> = emptyList(),
    val weaknesses: List<String> = emptyList(),
    @SerializedName("suggested_improvements") val suggestedImprovements: List<String> = emptyList(),
    @SerializedName("recommended_practice_topics") val recommendedPracticeTopics: List<String> = emptyList(),
    @SerializedName("summary_message") val summaryMessage: String = "",
)

data class InterviewSessionDto(
    val id: String,
    @SerializedName("job_role") val jobRole: String,
    @SerializedName("interview_type") val interviewType: String,
    val difficulty: String,
    @SerializedName("duration_minutes") val durationMinutes: Int,
    val status: String,
    val questions: List<InterviewQuestionDto> = emptyList(),
    val report: InterviewReportDto? = null,
)

data class ResumeDto(
    val id: String,
    val title: String,
    @SerializedName("full_name") val fullName: String,
    val email: String,
    val phone: String = "",
    val location: String = "",
    val headline: String = "",
    val summary: String = "",
    val skills: List<SkillDto> = emptyList(),
    @SerializedName("is_primary") val isPrimary: Boolean = false,
)

data class ResumeAnalysisDto(
    @SerializedName("ats_score") val atsScore: Int = 0,
    @SerializedName("missing_keywords") val missingKeywords: List<String> = emptyList(),
    val suggestions: List<String> = emptyList(),
    @SerializedName("improved_summary") val improvedSummary: String = "",
)

data class ResumeAnalyzeResponseDto(val analysis: ResumeAnalysisDto)

data class CodingQuestionDto(
    val id: String,
    val title: String,
    @SerializedName("question_type") val questionType: String = "coding",
    @SerializedName("language_category") val languageCategory: String = "Python",
    val difficulty: String = "easy",
    val description: String = "",
    @SerializedName("input_format") val inputFormat: String = "",
    @SerializedName("output_format") val outputFormat: String = "",
    val constraints: String = "",
    @SerializedName("example_input") val exampleInput: String = "",
    @SerializedName("example_output") val exampleOutput: String = "",
    @SerializedName("mcq_options") val mcqOptions: List<String> = emptyList(),
    val points: Int = 10,
    @SerializedName("is_solved") val isSolved: Boolean = false,
    @SerializedName("is_bookmarked") val isBookmarked: Boolean = false,
)

data class CodingSubmissionDto(
    val id: String,
    val status: String,
    @SerializedName("passed_test_cases") val passedTestCases: Int = 0,
    @SerializedName("total_test_cases") val totalTestCases: Int = 0,
    @SerializedName("execution_output") val executionOutput: String = "",
)

data class DashboardStatsNumbersDto(
    @SerializedName("applications_count") val applicationsCount: Int = 0,
    @SerializedName("saved_jobs_count") val savedJobsCount: Int = 0,
    @SerializedName("enrolled_courses_count") val enrolledCoursesCount: Int = 0,
    @SerializedName("certificates_count") val certificatesCount: Int = 0,
    @SerializedName("interviews_completed") val interviewsCompleted: Int = 0,
    @SerializedName("average_interview_score") val averageInterviewScore: Double? = null,
    @SerializedName("coding_solved") val codingSolved: Int = 0,
    @SerializedName("coding_points") val codingPoints: Int = 0,
)

data class DashboardDto(
    @SerializedName("welcome_name") val welcomeName: String = "",
    @SerializedName("profile_completion_pct") val profileCompletionPct: Int = 0,
    val stats: DashboardStatsNumbersDto = DashboardStatsNumbersDto(),
    @SerializedName("recommended_jobs") val recommendedJobs: List<JobDto> = emptyList(),
)

data class NotificationDto(
    val id: String,
    val title: String,
    val message: String,
    @SerializedName("notification_type") val type: String = "general",
    @SerializedName("is_read") val isRead: Boolean = false,
    @SerializedName("created_at") val createdAt: String = "",
)

interface CareerHubApi {
    @POST("auth/login/")
    suspend fun login(@Body body: Map<String, String>): AuthResponseDto

    @POST("auth/register/")
    suspend fun register(@Body body: Map<String, String>): AuthResponseDto

    @POST("auth/verify-email/")
    suspend fun verifyEmail(@Body body: Map<String, String>): Map<String, Any>

    @POST("auth/forgot-password/")
    suspend fun forgotPassword(@Body body: Map<String, String>): Map<String, String>

    @GET("auth/me/")
    suspend fun getMe(): UserDto

    @GET("profiles/me/")
    suspend fun getMyProfile(): UserProfileDto

    @PUT("profiles/me/")
    suspend fun updateProfile(@Body body: Map<String, @JvmSuppressWildcards Any?>): UserProfileDto

    @POST("profiles/skills/")
    suspend fun saveSkills(@Body body: Map<String, @JvmSuppressWildcards Any>): List<SkillDto>

    @GET("jobs/")
    suspend fun getJobs(
        @Query("keyword") keyword: String? = null,
        @Query("location") location: String? = null,
        @Query("work_mode") workMode: String? = null,
    ): PaginatedResponse<JobDto>

    @GET("jobs/recommended/")
    suspend fun getRecommendedJobs(): List<JobDto>

    @GET("jobs/{id}/")
    suspend fun getJobDetail(@Path("id") id: String): JobDto

    @POST("jobs/{id}/save/")
    suspend fun toggleSaveJob(@Path("id") id: String): Map<String, Any>

    @POST("jobs/{id}/apply/")
    suspend fun applyToJob(@Path("id") id: String, @Body body: Map<String, String>): JobApplicationDto

    @GET("applications/")
    suspend fun getMyApplications(): PaginatedResponse<JobApplicationDto>

    @POST("applications/{id}/withdraw/")
    suspend fun withdrawApplication(@Path("id") id: String): JobApplicationDto

    @GET("courses/")
    suspend fun getCourses(@Query("search") search: String? = null): PaginatedResponse<CourseDto>

    @GET("courses/{id}/")
    suspend fun getCourseDetail(@Path("id") id: String): CourseDto

    @POST("courses/{id}/enroll/")
    suspend fun enrollCourse(@Path("id") id: String): Map<String, Any>

    @POST("learning/lessons/{id}/complete/")
    suspend fun completeLesson(@Path("id") id: String): Map<String, Any>

    @GET("courses/my-learning/")
    suspend fun getMyLearning(): List<Map<String, Any>>

    @POST("interviews/start/")
    suspend fun startInterview(@Body body: Map<String, @JvmSuppressWildcards Any>): InterviewSessionDto

    @POST("interviews/{id}/answer/")
    suspend fun submitAnswer(@Path("id") sessionId: String, @Body body: Map<String, String>): Map<String, Any>

    @POST("interviews/{id}/finish/")
    suspend fun finishInterview(@Path("id") sessionId: String): InterviewReportDto

    @GET("resumes/")
    suspend fun getResumes(): PaginatedResponse<ResumeDto>

    @POST("resumes/")
    suspend fun createResume(@Body body: Map<String, @JvmSuppressWildcards Any>): ResumeDto

    @POST("resumes/{id}/analyze/")
    suspend fun analyzeResume(@Path("id") id: String, @Body body: Map<String, String>): ResumeAnalyzeResponseDto

    @GET("resumes/{id}/download/")
    suspend fun downloadResumePdf(@Path("id") id: String): ResponseBody

    @GET("coding/questions/")
    suspend fun getCodingQuestions(@Query("language_category") language: String? = null): PaginatedResponse<CodingQuestionDto>

    @POST("coding/submissions/")
    suspend fun submitCoding(@Body body: Map<String, @JvmSuppressWildcards Any>): CodingSubmissionDto

    @GET("analytics/dashboard/")
    suspend fun getDashboard(): DashboardDto

    @GET("notifications/")
    suspend fun getNotifications(): PaginatedResponse<NotificationDto>

    @PATCH("notifications/{id}/read/")
    suspend fun markNotificationRead(@Path("id") id: String): NotificationDto

    @POST("ai/assistant/")
    suspend fun askAiAssistant(@Body body: Map<String, String>): Map<String, Any>
}
