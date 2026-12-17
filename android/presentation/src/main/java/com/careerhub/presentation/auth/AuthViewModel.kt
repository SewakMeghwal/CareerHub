package com.careerhub.presentation.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.careerhub.core.util.Resource
import com.careerhub.domain.model.User
import com.careerhub.domain.repository.AuthRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

data class AuthUiState(
    val loading: Boolean = false,
    val user: User? = null,
    val error: String? = null,
    val infoMessage: String? = null,
)

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val authRepository: AuthRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(AuthUiState())
    val uiState: StateFlow<AuthUiState> = _uiState

    val darkMode: StateFlow<Boolean> = authRepository.observeDarkMode()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), false)

    fun checkSession(onAuthenticated: () -> Unit, onUnauthenticated: () -> Unit) {
        viewModelScope.launch {
            when (val res = authRepository.getMe()) {
                is Resource.Success -> {
                    _uiState.value = AuthUiState(user = res.data)
                    onAuthenticated()
                }
                else -> onUnauthenticated()
            }
        }
    }

    fun login(email: String, password: String, onSuccess: () -> Unit) {
        viewModelScope.launch {
            _uiState.value = AuthUiState(loading = true)
            when (val res = authRepository.login(email.trim(), password)) {
                is Resource.Success -> {
                    _uiState.value = AuthUiState(user = res.data)
                    onSuccess()
                }
                is Resource.Error -> _uiState.value = AuthUiState(error = res.message)
                Resource.Loading -> Unit
            }
        }
    }

    fun register(fullName: String, email: String, password: String, role: String, onSuccess: () -> Unit) {
        viewModelScope.launch {
            _uiState.value = AuthUiState(loading = true)
            when (val res = authRepository.register(fullName.trim(), email.trim(), password, role)) {
                is Resource.Success -> {
                    _uiState.value = AuthUiState(user = res.data)
                    onSuccess()
                }
                is Resource.Error -> _uiState.value = AuthUiState(error = res.message)
                Resource.Loading -> Unit
            }
        }
    }

    fun forgotPassword(email: String) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(loading = true, error = null)
            when (val res = authRepository.forgotPassword(email.trim())) {
                is Resource.Success -> _uiState.value = _uiState.value.copy(loading = false, infoMessage = res.data)
                is Resource.Error -> _uiState.value = _uiState.value.copy(loading = false, error = res.message)
                Resource.Loading -> Unit
            }
        }
    }

    fun toggleDarkMode(enabled: Boolean) {
        viewModelScope.launch { authRepository.setDarkMode(enabled) }
    }

    fun logout(onDone: () -> Unit) {
        viewModelScope.launch {
            authRepository.logout()
            _uiState.value = AuthUiState()
            onDone()
        }
    }
}
