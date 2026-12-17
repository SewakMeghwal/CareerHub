package com.careerhub.presentation.dashboard

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.careerhub.core.components.*
import com.careerhub.core.theme.IndigoPrimary
import com.careerhub.core.util.Resource
import com.careerhub.core.util.formatInrSalary
import com.careerhub.domain.model.DashboardStats
import com.careerhub.domain.repository.DashboardRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class DashboardViewModel @Inject constructor(
    private val repo: DashboardRepository,
) : ViewModel() {
    private val _state = MutableStateFlow<Resource<DashboardStats>>(Resource.Loading)
    val state: StateFlow<Resource<DashboardStats>> = _state

    init { load() }

    fun load() {
        viewModelScope.launch {
            _state.value = Resource.Loading
            _state.value = repo.getDashboard()
        }
    }
}

@Composable
fun DashboardScreen(
    onJobClick: (String) -> Unit,
    onOpenPractice: () -> Unit,
    viewModel: DashboardViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsState()

    when (val res = state) {
        is Resource.Loading -> Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            ShimmerBox(Modifier.fillMaxWidth().height(90.dp))
            ShimmerBox(Modifier.fillMaxWidth().height(120.dp))
        }
        is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.load() })
        is Resource.Success -> {
            val data = res.data
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                item {
                    Text("Welcome, ${data.welcomeName}", style = MaterialTheme.typography.headlineMedium)
                    Text("Your career momentum at a glance", color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                item {
                    CareerHubCard {
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text("Profile Completion", fontWeight = FontWeight.SemiBold)
                            Text("${data.profileCompletionPct}%", color = IndigoPrimary, fontWeight = FontWeight.Bold)
                        }
                        Spacer(Modifier.height(8.dp))
                        LinearProgressIndicator(
                            progress = { data.profileCompletionPct / 100f },
                            modifier = Modifier.fillMaxWidth().height(8.dp),
                            color = IndigoPrimary,
                        )
                    }
                }
                item {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        CareerHubCard(Modifier.weight(1f)) {
                            Text("Applications", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("${data.applicationsCount}", style = MaterialTheme.typography.titleLarge)
                        }
                        CareerHubCard(Modifier.weight(1f)) {
                            Text("Courses", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("${data.enrolledCoursesCount}", style = MaterialTheme.typography.titleLarge)
                        }
                    }
                }
                item {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        CareerHubCard(Modifier.weight(1f)) {
                            Text("Interviews", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("${data.interviewsCompleted}", style = MaterialTheme.typography.titleLarge)
                        }
                        CareerHubCard(Modifier.weight(1f)) {
                            Text("Coding Solved", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("${data.codingSolved} (${data.codingPoints} pts)", style = MaterialTheme.typography.titleMedium)
                        }
                    }
                }
                item {
                    CareerHubButton(
                        text = "Launch AI Interview & Resume Studio",
                        onClick = onOpenPractice,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
                item {
                    Text("Recommended Jobs", style = MaterialTheme.typography.titleMedium)
                }
                items(data.recommendedJobs) { job ->
                    CareerHubCard(onClick = { onJobClick(job.id) }) {
                        Text(job.title, style = MaterialTheme.typography.titleMedium)
                        Text("${job.company?.name ?: ""} • ${job.location}", color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.height(6.dp))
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
