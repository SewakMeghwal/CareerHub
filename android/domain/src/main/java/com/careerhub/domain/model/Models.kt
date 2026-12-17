package com.careerhub.domain.model

data class User(
    val id: String,
    val email: String,
    val fullName: String,
    val role: String,
    val isEmailVerified: Boolean,
    val profileCompletion: Int,
    val onboardingCompleted: Boolean,
)

data class UserProfile(
    val id: String,
    val email: String,
    val fullName: String,
    val phone: String,
    val location: String,
    val headline: String,
    val bio: String,
    val preferredJobRole: String,
    val expectedSalary: Int?,
    val experienceLevel: String,
    val linkedinUrl: String,
    val githubUrl: String,
    val portfolioUrl: String,
    val careerInterests: List<String>,
    val skills: List<String>,
    val profileCompletionPct: Int,
    val onboardingCompleted: Boolean,
)

data class Company(
    val id: String,
    val name: String,
    val logoUrl: String?,
    val industry: String,
    val location: String,
)

data class Job(
    val id: String,
    val title: String,
    val company: Company?,
    val location: String,
    val salaryMin: Int?,
    val salaryMax: Int?,
    val experienceMin: Int,
    val experienceMax: Int,
    val employmentType: String,
    val workMode: String,
    val description: String,
    val responsibilities: List<String>,
    val requirements: List<String>,
    val benefits: List<String>,
    val skills: List<String>,
    val deadline: String?,
    val isFeatured: Boolean,
    val isSaved: Boolean,
    val hasApplied: Boolean,
)

data class JobApplication(
    val id: String,
    val jobTitle: String,
    val companyName: String,
    val status: String,
    val createdAt: String,
    val interviewScheduledAt: String?,
    val interviewMeetingLink: String?,
)

data class Lesson(
    val id: String,
    val order: Int,
    val title: String,
    val description: String,
    val videoUrl: String,
    val durationMinutes: Int,
    val contentMarkdown: String,
    val isCompleted: Boolean,
)

data class Course(
    val id: String,
    val title: String,
    val categoryName: String,
    val instructorName: String,
    val difficulty: String,
    val durationMinutes: Int,
    val description: String,
    val thumbnailUrl: String,
    val lessonsCount: Int,
    val isEnrolled: Boolean,
    val isBookmarked: Boolean,
    val progressPct: Int,
    val lessons: List<Lesson> = emptyList(),
)

data class InterviewFeedback(
    val aiConfigured: Boolean,
    val technicalScore: Int?,
    val communicationScore: Int?,
    val clarityScore: Int?,
    val completenessScore: Int?,
    val problemSolvingScore: Int?,
    val feedbackSummary: String,
    val strengths: List<String>,
    val improvements: List<String>,
)

data class InterviewQuestion(
    val id: String,
    val order: Int,
    val category: String,
    val questionText: String,
)

data class InterviewReport(
    val aiConfigured: Boolean,
    val overallScore: Int?,
    val technicalScore: Int?,
    val communicationScore: Int?,
    val strengths: List<String>,
    val weaknesses: List<String>,
    val suggestedImprovements: List<String>,
    val recommendedPracticeTopics: List<String>,
    val summaryMessage: String,
)

data class InterviewSession(
    val id: String,
    val jobRole: String,
    val interviewType: String,
    val difficulty: String,
    val durationMinutes: Int,
    val status: String,
    val questions: List<InterviewQuestion>,
    val report: InterviewReport?,
)

data class Resume(
    val id: String,
    val title: String,
    val fullName: String,
    val email: String,
    val phone: String,
    val location: String,
    val headline: String,
    val summary: String,
    val skills: List<String>,
    val isPrimary: Boolean,
)

data class ResumeAnalysis(
    val atsScore: Int,
    val missingKeywords: List<String>,
    val suggestions: List<String>,
    val improvedSummary: String,
)

data class CodingQuestion(
    val id: String,
    val title: String,
    val questionType: String,
    val languageCategory: String,
    val difficulty: String,
    val description: String,
    val inputFormat: String,
    val outputFormat: String,
    val constraints: String,
    val exampleInput: String,
    val exampleOutput: String,
    val mcqOptions: List<String>,
    val points: Int,
    val isSolved: Boolean,
    val isBookmarked: Boolean,
)

data class CodingSubmission(
    val id: String,
    val status: String,
    val passedTestCases: Int,
    val totalTestCases: Int,
    val executionOutput: String,
)

data class DashboardStats(
    val welcomeName: String,
    val profileCompletionPct: Int,
    val applicationsCount: Int,
    val savedJobsCount: Int,
    val enrolledCoursesCount: Int,
    val certificatesCount: Int,
    val interviewsCompleted: Int,
    val averageInterviewScore: Double?,
    val codingSolved: Int,
    val codingPoints: Int,
    val recommendedJobs: List<Job>,
)

data class AppNotification(
    val id: String,
    val title: String,
    val message: String,
    val type: String,
    val isRead: Boolean,
    val createdAt: String,
)
