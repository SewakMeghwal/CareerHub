package com.careerhub.data.repository

import com.careerhub.core.util.Resource
import com.careerhub.data.local.TokenDataStore
import com.careerhub.data.remote.*
import com.careerhub.domain.model.*
import com.careerhub.domain.repository.*
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject

private suspend fun <T> safeCall(block: suspend () -> T): Resource<T> = try {
    Resource.Success(block())
} catch (e: Exception) {
    Resource.Error(e.localizedMessage ?: "Network request failed")
}

private fun UserDto.toDomain() = User(id, email, fullName, role, isEmailVerified, profileCompletion, onboardingCompleted)

private fun JobDto.toDomain() = Job(
    id = id,
    title = title,
    company = companyDetail?.let { Company(it.id, it.name, it.logoUrl, it.industry, it.location) },
    location = location,
    salaryMin = salaryMin,
    salaryMax = salaryMax,
    experienceMin = experienceMin,
    experienceMax = experienceMax,
    employmentType = employmentType,
    workMode = workMode,
    description = description,
    responsibilities = responsibilities,
    requirements = requirements,
    benefits = benefits,
    skills = jobSkills.map { it.name },
    deadline = deadline,
    isFeatured = isFeatured,
    isSaved = isSaved,
    hasApplied = hasApplied,
)

private fun CourseDto.toDomain() = Course(
    id = id,
    title = title,
    categoryName = categoryDetail?.name ?: "General",
    instructorName = instructorName,
    difficulty = difficulty,
    durationMinutes = durationMinutes,
    description = description,
    thumbnailUrl = thumbnailUrl,
    lessonsCount = lessonsCount,
    isEnrolled = isEnrolled,
    isBookmarked = isBookmarked,
    progressPct = progressPct,
    lessons = lessons.map { Lesson(it.id, it.order, it.title, it.description, it.videoUrl, it.durationMinutes, it.contentMarkdown, it.isCompleted) },
)

class AuthRepositoryImpl @Inject constructor(
    private val api: CareerHubApi,
    private val store: TokenDataStore,
) : AuthRepository {
    override suspend fun login(email: String, password: String) = safeCall {
        val res = api.login(mapOf("email" to email, "password" to password))
        store.saveTokens(res.tokens.access, res.tokens.refresh)
        res.user.toDomain()
    }

    override suspend fun register(fullName: String, email: String, password: String, role: String) = safeCall {
        val res = api.register(mapOf("full_name" to fullName, "email" to email, "password" to password, "role" to role))
        store.saveTokens(res.tokens.access, res.tokens.refresh)
        res.user.toDomain()
    }

    override suspend fun verifyEmail(email: String, code: String) = safeCall {
        api.verifyEmail(mapOf("email" to email, "code" to code))
        api.getMe().toDomain()
    }

    override suspend fun forgotPassword(email: String) = safeCall {
        api.forgotPassword(mapOf("email" to email))["detail"] ?: "Reset code sent"
    }

    override suspend fun getMe() = safeCall { api.getMe().toDomain() }
    override suspend fun logout() = store.clearTokens()
    override fun observeDarkMode(): Flow<Boolean> = store.observeDarkMode()
    override suspend fun setDarkMode(enabled: Boolean) = store.setDarkMode(enabled)
}

class ProfileRepositoryImpl @Inject constructor(private val api: CareerHubApi) : ProfileRepository {
    override suspend fun getMyProfile() = safeCall { api.getMyProfile().toDomain() }
    override suspend fun updateProfile(fields: Map<String, Any?>) = safeCall { api.updateProfile(fields).toDomain() }
    override suspend fun saveSkills(skills: List<String>) = safeCall {
        api.saveSkills(mapOf("skills" to skills))
        Unit
    }

    private fun UserProfileDto.toDomain() = UserProfile(
        id, email, fullName, phone, location, headline, bio, preferredJobRole,
        expectedSalary, experienceLevel, linkedinUrl, githubUrl, portfolioUrl,
        careerInterests, skills.map { it.name }, profileCompletionPct, onboardingCompleted,
    )
}

class JobRepositoryImpl @Inject constructor(private val api: CareerHubApi) : JobRepository {
    override suspend fun getJobs(keyword: String?, location: String?, workMode: String?) = safeCall {
        api.getJobs(keyword, location, workMode).results.map { it.toDomain() }
    }
    override suspend fun getRecommendedJobs() = safeCall { api.getRecommendedJobs().map { it.toDomain() } }
    override suspend fun getJobDetail(id: String) = safeCall { api.getJobDetail(id).toDomain() }
    override suspend fun toggleSaveJob(id: String) = safeCall { api.toggleSaveJob(id)["saved"] as? Boolean ?: false }
    override suspend fun applyToJob(id: String, coverLetter: String) = safeCall {
        api.applyToJob(id, mapOf("cover_letter" to coverLetter)).toDomain()
    }
    override suspend fun getMyApplications() = safeCall {
        api.getMyApplications().results.map { it.toDomain() }
    }
    override suspend fun withdrawApplication(id: String) = safeCall {
        api.withdrawApplication(id).toDomain()
    }

    private fun JobApplicationDto.toDomain() = JobApplication(
        id = id,
        jobTitle = jobDetail?.title ?: "Job",
        companyName = jobDetail?.companyDetail?.name ?: "",
        status = status,
        createdAt = createdAt,
        interviewScheduledAt = interviewScheduledAt,
        interviewMeetingLink = interviewMeetingLink,
    )
}

class LearningRepositoryImpl @Inject constructor(private val api: CareerHubApi) : LearningRepository {
    override suspend fun getCourses(search: String?) = safeCall { api.getCourses(search).results.map { it.toDomain() } }
    override suspend fun getCourseDetail(id: String) = safeCall { api.getCourseDetail(id).toDomain() }
    override suspend fun enrollCourse(id: String) = safeCall { api.enrollCourse(id); Unit }
    override suspend fun completeLesson(lessonId: String) = safeCall {
        (api.completeLesson(lessonId)["progress_pct"] as? Number)?.toInt() ?: 0
    }
    override suspend fun getMyLearning() = safeCall { emptyList<Course>() }
}

class InterviewRepositoryImpl @Inject constructor(private val api: CareerHubApi) : InterviewRepository {
    override suspend fun startInterview(jobRole: String, experienceLevel: String, interviewType: String, difficulty: String, durationMinutes: Int) = safeCall {
        val dto = api.startInterview(mapOf(
            "job_role" to jobRole,
            "experience_level" to experienceLevel,
            "interview_type" to interviewType,
            "difficulty" to difficulty,
            "duration_minutes" to durationMinutes,
        ))
        InterviewSession(
            id = dto.id,
            jobRole = dto.jobRole,
            interviewType = dto.interviewType,
            difficulty = dto.difficulty,
            durationMinutes = dto.durationMinutes,
            status = dto.status,
            questions = dto.questions.map { InterviewQuestion(it.id, it.order, it.category, it.questionText) },
            report = null,
        )
    }

    override suspend fun submitAnswer(sessionId: String, questionId: String, answerText: String) = safeCall {
        val raw = api.submitAnswer(sessionId, mapOf("question_id" to questionId, "answer_text" to answerText))
        val fb = raw["feedback"] as? Map<*, *>
        InterviewFeedback(
            aiConfigured = fb?.get("ai_configured") as? Boolean ?: false,
            technicalScore = (fb?.get("technical_score") as? Number)?.toInt(),
            communicationScore = (fb?.get("communication_score") as? Number)?.toInt(),
            clarityScore = (fb?.get("clarity_score") as? Number)?.toInt(),
            completenessScore = (fb?.get("completeness_score") as? Number)?.toInt(),
            problemSolvingScore = (fb?.get("problem_solving_score") as? Number)?.toInt(),
            feedbackSummary = fb?.get("feedback_summary")?.toString() ?: "Answer saved.",
            strengths = emptyList(),
            improvements = emptyList(),
        )
    }

    override suspend fun finishInterview(sessionId: String) = safeCall {
        val r = api.finishInterview(sessionId)
        InterviewReport(r.aiConfigured, r.overallScore, r.technicalScore, r.communicationScore, r.strengths, r.weaknesses, r.suggestedImprovements, r.recommendedPracticeTopics, r.summaryMessage)
    }
}

class ResumeRepositoryImpl @Inject constructor(private val api: CareerHubApi) : ResumeRepository {
    override suspend fun getResumes() = safeCall { api.getResumes().results.map { it.toDomain() } }
    override suspend fun createResume(title: String, fullName: String, email: String, headline: String, summary: String, skills: List<String>) = safeCall {
        api.createResume(mapOf(
            "title" to title,
            "full_name" to fullName,
            "email" to email,
            "headline" to headline,
            "summary" to summary,
            "skills" to skills.map { mapOf("name" to it) },
        )).toDomain()
    }
    override suspend fun analyzeResume(resumeId: String, jobDescription: String) = safeCall {
        val a = api.analyzeResume(resumeId, mapOf("job_description" to jobDescription)).analysis
        ResumeAnalysis(a.atsScore, a.missingKeywords, a.suggestions, a.improvedSummary)
    }
    override suspend fun downloadResumePdf(resumeId: String) = safeCall { api.downloadResumePdf(resumeId).bytes() }

    private fun ResumeDto.toDomain() = Resume(id, title, fullName, email, phone, location, headline, summary, skills.map { it.name }, isPrimary)
}

class CodingRepositoryImpl @Inject constructor(private val api: CareerHubApi) : CodingRepository {
    override suspend fun getQuestions(language: String?) = safeCall {
        api.getCodingQuestions(language).results.map {
            CodingQuestion(it.id, it.title, it.questionType, it.languageCategory, it.difficulty, it.description, it.inputFormat, it.outputFormat, it.constraints, it.exampleInput, it.exampleOutput, it.mcqOptions, it.points, it.isSolved, it.isBookmarked)
        }
    }
    override suspend fun submitMcq(questionId: String, selectedOption: Int) = safeCall {
        val s = api.submitCoding(mapOf("question" to questionId, "selected_option" to selectedOption))
        CodingSubmission(s.id, s.status, s.passedTestCases, s.totalTestCases, s.executionOutput)
    }
    override suspend fun submitCode(questionId: String, language: String, sourceCode: String) = safeCall {
        val s = api.submitCoding(mapOf("question" to questionId, "language" to language, "source_code" to sourceCode))
        CodingSubmission(s.id, s.status, s.passedTestCases, s.totalTestCases, s.executionOutput)
    }
}

class DashboardRepositoryImpl @Inject constructor(private val api: CareerHubApi) : DashboardRepository {
    override suspend fun getDashboard() = safeCall {
        val d = api.getDashboard()
        DashboardStats(
            welcomeName = d.welcomeName,
            profileCompletionPct = d.profileCompletionPct,
            applicationsCount = d.stats.applicationsCount,
            savedJobsCount = d.stats.savedJobsCount,
            enrolledCoursesCount = d.stats.enrolledCoursesCount,
            certificatesCount = d.stats.certificatesCount,
            interviewsCompleted = d.stats.interviewsCompleted,
            averageInterviewScore = d.stats.averageInterviewScore,
            codingSolved = d.stats.codingSolved,
            codingPoints = d.stats.codingPoints,
            recommendedJobs = d.recommendedJobs.map { it.toDomain() },
        )
    }
    override suspend fun getNotifications() = safeCall {
        api.getNotifications().results.map { AppNotification(it.id, it.title, it.message, it.type, it.isRead, it.createdAt) }
    }
    override suspend fun markNotificationRead(id: String) = safeCall { api.markNotificationRead(id); Unit }
    override suspend fun askAiAssistant(message: String) = safeCall {
        api.askAiAssistant(mapOf("message" to message))["reply"]?.toString() ?: ""
    }
}
