package com.careerhub.presentation.learning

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
import com.careerhub.domain.model.Course
import com.careerhub.domain.repository.LearningRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class LearningViewModel @Inject constructor(
    private val repo: LearningRepository,
) : ViewModel() {
    private val _courses = MutableStateFlow<Resource<List<Course>>>(Resource.Loading)
    val courses: StateFlow<Resource<List<Course>>> = _courses

    init { load() }

    fun load(search: String? = null) {
        viewModelScope.launch {
            _courses.value = Resource.Loading
            _courses.value = repo.getCourses(search)
        }
    }

    fun enroll(courseId: String) {
        viewModelScope.launch {
            repo.enrollCourse(courseId)
            load()
        }
    }
}

@Composable
fun LearningScreen(viewModel: LearningViewModel = hiltViewModel()) {
    val state by viewModel.courses.collectAsState()
    var search by remember { mutableStateOf("") }

    Column(Modifier.fillMaxSize().padding(16.dp)) {
        Text("Learning Hub", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(10.dp))
        OutlinedTextField(
            value = search,
            onValueChange = {
                search = it
                viewModel.load(search.ifBlank { null })
            },
            label = { Text("Search courses (Python, Django, Android...)") },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
        )
        Spacer(Modifier.height(12.dp))
        when (val res = state) {
            is Resource.Loading -> ShimmerBox(Modifier.fillMaxWidth().height(120.dp))
            is Resource.Error -> ErrorState(res.message, onRetry = { viewModel.load() })
            is Resource.Success -> LazyColumn(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                items(res.data) { course ->
                    CareerHubCard {
                        Text(course.title, style = MaterialTheme.typography.titleMedium)
                        Text("${course.instructorName} • ${course.difficulty} • ${course.durationMinutes} min", color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.height(8.dp))
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            StatusBadge(course.categoryName)
                            if (course.isEnrolled) {
                                StatusBadge("Enrolled (${course.progressPct}%)", tone = "green")
                            } else {
                                TextButton(onClick = { viewModel.enroll(course.id) }) { Text("Enroll") }
                            }
                        }
                    }
                }
            }
        }
    }
}
