package com.careerhub.presentation.jobs

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.careerhub.core.components.*
import com.careerhub.core.theme.BrandBlue
import com.careerhub.core.theme.MutedText
import com.careerhub.core.util.Resource
import com.careerhub.core.util.formatInrSalary
import com.careerhub.domain.model.Job
import com.careerhub.domain.model.JobApplication
import com.careerhub.domain.repository.JobRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class JobsViewModel @Inject constructor(
    private val repo: JobRepository,
) : ViewModel() {
    private val _jobs = MutableStateFlow<Resource<List<Job>>>(Resource.Loading)
    val jobs: StateFlow<Resource<List<Job>>> = _jobs

    private val _selectedJob = MutableStateFlow<Resource<Job>>(Resource.Loading)
    val selectedJob: StateFlow<Resource<Job>> = _selectedJob

    private val _applications = MutableStateFlow<Resource<List<JobApplication>>>(Resource.Loading)
    val applications: StateFlow<Resource<List<JobApplication>>> = _applications

    private val _actionMessage = MutableStateFlow<String?>(null)
    val actionMessage: StateFlow<String?> = _actionMessage

    init { loadJobs() }

    fun loadJobs(keyword: String? = null, workMode: String? = null) {
        viewModelScope.launch {
            _jobs.value = Resource.Loading
            _jobs.value = repo.getJobs(keyword = keyword?.ifBlank { null }, workMode = workMode)
        }
    }

    fun loadJobDetail(id: String) {
        viewModelScope.launch {
            _selectedJob.value = Resource.Loading
            _selectedJob.value = repo.getJobDetail(id)
        }
    }

    fun apply(jobId: String, coverLetter: String) {
        viewModelScope.launch {
            when (val res = repo.applyToJob(jobId, coverLetter)) {
                is Resource.Success -> {
                    _actionMessage.value = "Application submitted!"
                    loadJobDetail(jobId)
                }
                is Resource.Error -> _actionMessage.value = res.message
                Resource.Loading -> Unit
            }
        }
    }

    fun toggleSave(jobId: String) {
        viewModelScope.launch {
            repo.toggleSaveJob(jobId)
            loadJobDetail(jobId)
        }
    }

    fun loadApplications() {
        viewModelScope.launch {
            _applications.value = Resource.Loading
            _applications.value = repo.getMyApplications()
        }
    }
}

@Composable
fun JobsScreen(
    onJobClick: (String) -> Unit,
    viewModel: JobsViewModel = hiltViewModel(),
) {
    var query by remember { mutableStateOf("") }
    var workMode by remember { mutableStateOf<String?>(null) }
    val state by viewModel.jobs.collectAsState()

    Column(Modifier.fillMaxSize().padding(16.dp)) {
        Text("Discover Jobs 🔥", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(12.dp))
        SearchFilterBar(
            query = query,
            onQueryChange = {
                query = it
                viewModel.loadJobs(query, workMode)
            },
        )
        Spacer(Modifier.height(10.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf(null to "All", "remote" to "Remote", "hybrid" to "Hybrid", "onsite" to "On-site").forEach { (mode, label) ->
                FilterChip(
                    selected = workMode == mode,
                    onClick = {
                        workMode = mode
                        viewModel.loadJobs(query, workMode)
                    },
                    label = { Text(label) },
                )
            }
        }
        Spacer(Modifier.height(12.dp))

        when (val res = state) {
            is Resource.Loading -> ShimmerBox(Modifier.fillMaxWidth().height(120.dp))
            is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.loadJobs(query, workMode) })
            is Resource.Success -> {
                if (res.data.isEmpty()) {
                    EmptyState("No jobs found", "Try adjusting your search or work mode filter.")
                } else {
                    LazyColumn(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        items(res.data) { job ->
                            CareerHubCard(onClick = { onJobClick(job.id) }) {
                                Text(job.title, style = MaterialTheme.typography.titleMedium)
                                Text("${job.company?.name ?: ""} • ${job.location}", color = MutedText)
                                Spacer(Modifier.height(8.dp))
                                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    StatusBadge(formatInrSalary(job.salaryMin, job.salaryMax))
                                    StatusBadge(job.workMode.uppercase())
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun JobDetailScreen(
    jobId: String,
    viewModel: JobsViewModel = hiltViewModel(),
) {
    LaunchedEffect(jobId) { viewModel.loadJobDetail(jobId) }
    val state by viewModel.selectedJob.collectAsState()
    val msg by viewModel.actionMessage.collectAsState()
    var coverLetter by remember { mutableStateOf("") }
    var selectedTab by remember { mutableIntStateOf(0) }
    val tabs = listOf("Description", "Requirement", "About")

    when (val res = state) {
        is Resource.Loading -> Box(Modifier.fillMaxSize().padding(24.dp)) { CircularProgressIndicator() }
        is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.loadJobDetail(jobId) })
        is Resource.Success -> {
            val job = res.data
            Column(Modifier.fillMaxSize()) {
                // Deep BrandBlue header matching Jôbizz Job Detail
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(BrandBlue, RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                        .padding(horizontal = 20.dp, vertical = 22.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Surface(shape = CircleShape, color = Color.White, modifier = Modifier.size(64.dp)) {
                        Box(contentAlignment = Alignment.Center) {
                            Text(
                                text = (job.company?.name ?: "C").take(1).uppercase(),
                                color = BrandBlue,
                                fontWeight = FontWeight.Bold,
                                style = MaterialTheme.typography.titleLarge,
                            )
                        }
                    }
                    Spacer(Modifier.height(10.dp))
                    Text(job.title, color = Color.White, style = MaterialTheme.typography.titleLarge)
                    Text(job.company?.name ?: "", color = Color.White.copy(alpha = 0.8f))
                    Spacer(Modifier.height(12.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(job.employmentType.replace("_", " "), job.workMode, "${job.experienceMin}-${job.experienceMax}y").forEach { tag ->
                            Surface(color = Color.White.copy(alpha = 0.16f), shape = RoundedCornerShape(50)) {
                                Text(tag, color = Color.White, style = MaterialTheme.typography.labelMedium, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                            }
                        }
                    }
                    Spacer(Modifier.height(14.dp))
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(formatInrSalary(job.salaryMin, job.salaryMax), color = Color.White, fontWeight = FontWeight.SemiBold)
                        Text(job.location, color = Color.White.copy(alpha = 0.85f))
                    }
                }

                TabRow(selectedTabIndex = selectedTab) {
                    tabs.forEachIndexed { idx, title ->
                        Tab(selected = selectedTab == idx, onClick = { selectedTab = idx }, text = { Text(title) })
                    }
                }

                LazyColumn(
                    modifier = Modifier.weight(1f),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    item {
                        when (selectedTab) {
                            0 -> Text(job.description, style = MaterialTheme.typography.bodyLarge)
                            1 -> Text(job.requirements.joinToString("\n• ", prefix = "• ").ifEmpty { job.description })
                            else -> Text("${job.company?.name ?: "Company"} • ${job.company?.industry ?: ""}\n${job.company?.location ?: ""}")
                        }
                    }
                    item {
                        OutlinedTextField(
                            value = coverLetter,
                            onValueChange = { coverLetter = it },
                            label = { Text("Cover Letter (Optional)") },
                            modifier = Modifier.fillMaxWidth(),
                        )
                        msg?.let {
                            Spacer(Modifier.height(8.dp))
                            Text(it, color = BrandBlue)
                        }
                    }
                }

                Row(
                    modifier = Modifier.fillMaxWidth().padding(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    CareerHubButton(
                        text = if (job.hasApplied) "Applied" else "Apply Now",
                        enabled = !job.hasApplied,
                        onClick = { viewModel.apply(job.id, coverLetter) },
                        modifier = Modifier.weight(1f),
                    )
                    OutlinedButton(
                        onClick = { viewModel.toggleSave(job.id) },
                        modifier = Modifier.height(52.dp),
                        shape = RoundedCornerShape(10.dp),
                    ) {
                        Text(if (job.isSaved) "Saved" else "Save")
                    }
                }
            }
        }
    }
}
