package com.careerhub.presentation.jobs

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
        Text("Discover Jobs", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(10.dp))
        OutlinedTextField(
            value = query,
            onValueChange = {
                query = it
                viewModel.loadJobs(query, workMode)
            },
            label = { Text("Search role, company, or skill") },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
        )
        Spacer(Modifier.height(8.dp))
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
                                Text("${job.company?.name ?: ""} • ${job.location}", color = MaterialTheme.colorScheme.onSurfaceVariant)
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

    when (val res = state) {
        is Resource.Loading -> Box(Modifier.fillMaxSize().padding(24.dp)) { CircularProgressIndicator() }
        is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.loadJobDetail(jobId) })
        is Resource.Success -> {
            val job = res.data
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                item {
                    Text(job.title, style = MaterialTheme.typography.headlineMedium)
                    Text("${job.company?.name ?: ""} • ${job.location}", color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Spacer(Modifier.height(8.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        StatusBadge(formatInrSalary(job.salaryMin, job.salaryMax))
                        StatusBadge(job.employmentType.replace("_", " ").uppercase())
                    }
                }
                item {
                    CareerHubCard {
                        Text("Description", style = MaterialTheme.typography.titleMedium)
                        Spacer(Modifier.height(6.dp))
                        Text(job.description)
                    }
                }
                item {
                    OutlinedTextField(
                        value = coverLetter,
                        onValueChange = { coverLetter = it },
                        label = { Text("Cover Note (optional)") },
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Spacer(Modifier.height(10.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        CareerHubButton(
                            text = if (job.hasApplied) "Applied" else "Apply Now",
                            enabled = !job.hasApplied,
                            onClick = { viewModel.apply(job.id, coverLetter) },
                            modifier = Modifier.weight(1f),
                        )
                        OutlinedButton(
                            onClick = { viewModel.toggleSave(job.id) },
                            modifier = Modifier.height(50.dp),
                        ) {
                            Text(if (job.isSaved) "Saved" else "Save")
                        }
                    }
                    msg?.let {
                        Spacer(Modifier.height(8.dp))
                        Text(it, color = MaterialTheme.colorScheme.primary)
                    }
                }
            }
        }
    }
}
