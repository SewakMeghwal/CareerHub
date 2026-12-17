package com.careerhub.domain.repository

import com.careerhub.core.util.Resource
import com.careerhub.domain.model.*
import kotlinx.coroutines.flow.Flow

interface AuthRepository {
    suspend fun login(email: String, password: String): Resource<User>
    suspend fun register(fullName: String, email: String, password: String, role: String): Resource<User>
    suspend fun verifyEmail(email: String, code: String): Resource<User>
    suspend fun forgotPassword(email: String): Resource<String>
    suspend fun getMe(): Resource<User>
    suspend fun logout()
    fun observeDarkMode(): Flow<Boolean>
    suspend fun setDarkMode(enabled: Boolean)
}

interface ProfileRepository {
    suspend fun getMyProfile(): Resource<UserProfile>
    suspend fun updateProfile(fields: Map<String, Any?>): Resource<UserProfile>
    suspend fun saveSkills(skills: List<String>): Resource<Unit>
}

interface JobRepository {
    suspend fun getJobs(keyword: String? = null, location: String? = null, workMode: String? = null): Resource<List<Job>>
    suspend fun getRecommendedJobs(): Resource<List<Job>>
    suspend fun getJobDetail(id: String): Resource<Job>
    suspend fun toggleSaveJob(id: String): Resource<Boolean>
    suspend fun applyToJob(id: String, coverLetter: String): Resource<JobApplication>
    suspend fun getMyApplications(): Resource<List<JobApplication>>
    suspend fun withdrawApplication(id: String): Resource<JobApplication>
}

interface LearningRepository {
    suspend fun getCourses(search: String? = null): Resource<List<Course>>
    suspend fun getCourseDetail(id: String): Resource<Course>
    suspend fun enrollCourse(id: String): Resource<Unit>
    suspend fun completeLesson(lessonId: String): Resource<Int>
    suspend fun getMyLearning(): Resource<List<Course>>
}

interface InterviewRepository {
    suspend fun startInterview(jobRole: String, experienceLevel: String, interviewType: String, difficulty: String, durationMinutes: Int): Resource<InterviewSession>
    suspend fun submitAnswer(sessionId: String, questionId: String, answerText: String): Resource<InterviewFeedback>
    suspend fun finishInterview(sessionId: String): Resource<InterviewReport>
}

interface ResumeRepository {
    suspend fun getResumes(): Resource<List<Resume>>
    suspend fun createResume(title: String, fullName: String, email: String, headline: String, summary: String, skills: List<String>): Resource<Resume>
    suspend fun analyzeResume(resumeId: String, jobDescription: String): Resource<ResumeAnalysis>
    suspend fun downloadResumePdf(resumeId: String): Resource<ByteArray>
}

interface CodingRepository {
    suspend fun getQuestions(language: String? = null): Resource<List<CodingQuestion>>
    suspend fun submitMcq(questionId: String, selectedOption: Int): Resource<CodingSubmission>
    suspend fun submitCode(questionId: String, language: String, sourceCode: String): Resource<CodingSubmission>
}

interface DashboardRepository {
    suspend fun getDashboard(): Resource<DashboardStats>
    suspend fun getNotifications(): Resource<List<AppNotification>>
    suspend fun markNotificationRead(id: String): Resource<Unit>
    suspend fun askAiAssistant(message: String): Resource<String>
}
