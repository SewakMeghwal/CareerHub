package com.careerhub.presentation.dashboard

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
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
import com.careerhub.core.theme.*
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
    var searchQuery by remember { mutableStateOf("") }

    when (val res = state) {
        is Resource.Loading -> Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            ShimmerBox(Modifier.fillMaxWidth().height(90.dp))
            ShimmerBox(Modifier.fillMaxWidth().height(150.dp))
        }
        is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.load() })
        is Resource.Success -> {
            val data = res.data
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(18.dp),
            ) {
                item {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column {
                            Text("Welcome Back!", color = MutedText, style = MaterialTheme.typography.bodyMedium)
                            Text("${data.welcomeName} 👋", style = MaterialTheme.typography.headlineMedium)
                        }
                        Surface(shape = CircleShape, color = BrandBlue, modifier = Modifier.size(46.dp)) {
                            Box(contentAlignment = Alignment.Center) {
                                Text(
                                    text = data.welcomeName.take(1).uppercase().ifEmpty { "C" },
                                    color = Color.White,
                                    fontWeight = FontWeight.Bold,
                                )
                            }
                        }
                    }
                }
                item {
                    SearchFilterBar(
                        query = searchQuery,
                        onQueryChange = { searchQuery = it },
                        onFilterClick = onOpenPractice,
                    )
                }
                item {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Text("Featured Jobs", style = MaterialTheme.typography.titleMedium)
                        Text("See all", color = MutedText, style = MaterialTheme.typography.labelMedium)
                    }
                    Spacer(Modifier.height(10.dp))
                    LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        items(data.recommendedJobs.take(5)) { job ->
                            FeaturedJobCard(
                                title = job.title,
                                companyName = job.company?.name ?: "Company",
                                salaryText = formatInrSalary(job.salaryMin, job.salaryMax),
                                location = job.location,
                                tags = listOf(job.employmentType.replace("_", " "), job.workMode, "${job.experienceMin}-${job.experienceMax}y"),
                                onClick = { onJobClick(job.id) },
                            )
                        }
                    }
                }
                item {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Text("Recommended Jobs", style = MaterialTheme.typography.titleMedium)
                        Text("See all", color = MutedText, style = MaterialTheme.typography.labelMedium)
                    }
                    Spacer(Modifier.height(10.dp))
                    val pairs = data.recommendedJobs.chunked(2)
                    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        pairs.forEachIndexed { rowIdx, rowJobs ->
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                rowJobs.forEachIndexed { colIdx, job ->
                                    val tint = if ((rowIdx + colIdx) % 2 == 0) PastelPink else PastelBlue
                                    RecommendedJobCard(
                                        title = job.title,
                                        companyName = job.company?.name ?: "Company",
                                        salaryText = formatInrSalary(job.salaryMin, job.salaryMax),
                                        tint = tint,
                                        onClick = { onJobClick(job.id) },
                                        modifier = Modifier.weight(1f),
                                    )
                                }
                                if (rowJobs.size == 1) Spacer(Modifier.weight(1f))
                            }
                        }
                    }
                }
                item {
                    CareerHubButton(
                        text = "AI Interview & Resume Studio",
                        onClick = onOpenPractice,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            }
        }
    }
}
