package com.careerhub.presentation.practice

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.careerhub.core.components.*
import com.careerhub.core.util.Resource
import com.careerhub.domain.model.*
import com.careerhub.domain.repository.*
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class PracticeViewModel @Inject constructor(
    private val interviewRepo: InterviewRepository,
    private val codingRepo: CodingRepository,
    private val resumeRepo: ResumeRepository,
    private val dashboardRepo: DashboardRepository,
) : ViewModel() {
    private val _session = MutableStateFlow<InterviewSession?>(null)
    val session: StateFlow<InterviewSession?> = _session

    private val _feedback = MutableStateFlow<InterviewFeedback?>(null)
    val feedback: StateFlow<InterviewFeedback?> = _feedback

    private val _report = MutableStateFlow<InterviewReport?>(null)
    val report: StateFlow<InterviewReport?> = _report

    private val _codingQuestions = MutableStateFlow<Resource<List<CodingQuestion>>>(Resource.Loading)
    val codingQuestions: StateFlow<Resource<List<CodingQuestion>>> = _codingQuestions

    private val _resumes = MutableStateFlow<Resource<List<Resume>>>(Resource.Loading)
    val resumes: StateFlow<Resource<List<Resume>>> = _resumes

    private val _assistantReply = MutableStateFlow<String?>(null)
    val assistantReply: StateFlow<String?> = _assistantReply

    init {
        loadCoding()
        loadResumes()
    }

    fun startInterview(role: String, type: String) {
        viewModelScope.launch {
            _report.value = null
            _feedback.value = null
            val res = interviewRepo.startInterview(role, "junior", type, "medium", 20)
            if (res is Resource.Success) _session.value = res.data
        }
    }

    fun submitAnswer(questionId: String, answer: String) {
        val s = _session.value ?: return
        viewModelScope.launch {
            val res = interviewRepo.submitAnswer(s.id, questionId, answer)
            if (res is Resource.Success) _feedback.value = res.data
        }
    }

    fun finishInterview() {
        val s = _session.value ?: return
        viewModelScope.launch {
            val res = interviewRepo.finishInterview(s.id)
            if (res is Resource.Success) _report.value = res.data
        }
    }

    fun loadCoding() {
        viewModelScope.launch {
            _codingQuestions.value = Resource.Loading
            _codingQuestions.value = codingRepo.getQuestions()
        }
    }

    fun loadResumes() {
        viewModelScope.launch {
            _resumes.value = Resource.Loading
            _resumes.value = resumeRepo.getResumes()
        }
    }

    fun askAssistant(msg: String) {
        viewModelScope.launch {
            when (val res = dashboardRepo.askAiAssistant(msg)) {
                is Resource.Success -> _assistantReply.value = res.data
                is Resource.Error -> _assistantReply.value = res.message
                Resource.Loading -> Unit
            }
        }
    }
}

@Composable
fun PracticeScreen(viewModel: PracticeViewModel = hiltViewModel()) {
    var selectedTab by remember { mutableIntStateOf(0) }
    val tabs = listOf("AI Interview", "Coding", "Resumes", "AI Coach")

    Column(Modifier.fillMaxSize()) {
        TabRow(selectedTabIndex = selectedTab) {
            tabs.forEachIndexed { idx, title ->
                Tab(selected = selectedTab == idx, onClick = { selectedTab = idx }, text = { Text(title) })
            }
        }

        when (selectedTab) {
            0 -> InterviewTab(viewModel)
            1 -> CodingTab(viewModel)
            2 -> ResumesTab(viewModel)
            3 -> AssistantTab(viewModel)
        }
    }
}

@Composable
private fun InterviewTab(viewModel: PracticeViewModel) {
    val session by viewModel.session.collectAsState()
    val feedback by viewModel.feedback.collectAsState()
    val report by viewModel.report.collectAsState()
    var role by remember { mutableStateOf("Backend Developer") }
    var type by remember { mutableStateOf("Python Interview") }
    var answer by remember { mutableStateOf("") }
    var qIndex by remember { mutableIntStateOf(0) }

    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        if (session == null) {
            item {
                CareerHubCard {
                    Text("AI Mock Interview", style = MaterialTheme.typography.titleLarge)
                    Spacer(Modifier.height(10.dp))
                    OutlinedTextField(value = role, onValueChange = { role = it }, label = { Text("Target Role") }, modifier = Modifier.fillMaxWidth())
                    Spacer(Modifier.height(8.dp))
                    OutlinedTextField(value = type, onValueChange = { type = it }, label = { Text("Interview Category") }, modifier = Modifier.fillMaxWidth())
                    Spacer(Modifier.height(12.dp))
                    CareerHubButton(text = "Start Mock Interview", onClick = { viewModel.startInterview(role, type) }, modifier = Modifier.fillMaxWidth())
                }
            }
        } else {
            val s = session!!
            val currentQ = s.questions.getOrNull(qIndex)
            if (currentQ != null && report == null) {
                item {
                    CareerHubCard {
                        Text("Question ${qIndex + 1} of ${s.questions.size}", style = MaterialTheme.typography.labelMedium)
                        Spacer(Modifier.height(6.dp))
                        Text(currentQ.questionText, style = MaterialTheme.typography.titleMedium)
                        Spacer(Modifier.height(12.dp))
                        OutlinedTextField(value = answer, onValueChange = { answer = it }, label = { Text("Your Answer") }, modifier = Modifier.fillMaxWidth(), minLines = 3)
                        Spacer(Modifier.height(10.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            CareerHubButton(text = "Submit Answer", onClick = { viewModel.submitAnswer(currentQ.id, answer) }, modifier = Modifier.weight(1f))
                            OutlinedButton(onClick = {
                                if (qIndex < s.questions.lastIndex) {
                                    qIndex++
                                    answer = ""
                                } else {
                                    viewModel.finishInterview()
                                }
                            }) {
                                Text(if (qIndex < s.questions.lastIndex) "Next" else "Finish")
                            }
                        }
                    }
                }
            }
            feedback?.let { fb ->
                item {
                    CareerHubCard {
                        Text("Evaluation Feedback", style = MaterialTheme.typography.titleMedium)
                        Text(fb.feedbackSummary)
                    }
                }
            }
            report?.let { r ->
                item {
                    CareerHubCard {
                        Text("Final Interview Report", style = MaterialTheme.typography.titleLarge)
                        Text(r.summaryMessage)
                        r.overallScore?.let { Text("Overall Score: $it / 100", style = MaterialTheme.typography.titleMedium) }
                    }
                }
            }
        }
    }
}

@Composable
private fun CodingTab(viewModel: PracticeViewModel) {
    val state by viewModel.codingQuestions.collectAsState()
    when (val res = state) {
        is Resource.Loading -> Box(Modifier.padding(16.dp)) { CircularProgressIndicator() }
        is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.loadCoding() })
        is Resource.Success -> LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(res.data) { q ->
                CareerHubCard {
                    Text(q.title, style = MaterialTheme.typography.titleMedium)
                    Spacer(Modifier.height(4.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        StatusBadge(q.languageCategory)
                        StatusBadge(q.difficulty, tone = q.difficulty)
                        if (q.isSolved) StatusBadge("Solved", tone = "green")
                    }
                }
            }
        }
    }
}

@Composable
private fun ResumesTab(viewModel: PracticeViewModel) {
    val state by viewModel.resumes.collectAsState()
    when (val res = state) {
        is Resource.Loading -> Box(Modifier.padding(16.dp)) { CircularProgressIndicator() }
        is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.loadResumes() })
        is Resource.Success -> LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(res.data) { r ->
                CareerHubCard {
                    Text(r.title, style = MaterialTheme.typography.titleMedium)
                    Text(r.headline, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    if (r.isPrimary) StatusBadge("Primary", tone = "green")
                }
            }
        }
    }
}

@Composable
private fun AssistantTab(viewModel: PracticeViewModel) {
    val reply by viewModel.assistantReply.collectAsState()
    var prompt by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("AI Career Coach", style = MaterialTheme.typography.titleLarge)
        OutlinedTextField(value = prompt, onValueChange = { prompt = it }, label = { Text("Ask about jobs, skills, or interviews...") }, modifier = Modifier.fillMaxWidth())
        CareerHubButton(text = "Ask CareerHub AI", onClick = { viewModel.askAssistant(prompt) }, modifier = Modifier.fillMaxWidth())
        reply?.let {
            CareerHubCard { Text(it) }
        }
    }
}
