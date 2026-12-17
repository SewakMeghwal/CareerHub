package com.careerhub.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.hilt.navigation.compose.hiltViewModel
import com.careerhub.core.theme.CareerHubTheme
import com.careerhub.presentation.auth.AuthViewModel
import com.careerhub.presentation.navigation.CareerHubNavHost
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            val authViewModel: AuthViewModel = hiltViewModel()
            val darkMode by authViewModel.darkMode.collectAsState()
            CareerHubTheme(darkTheme = darkMode) {
                CareerHubNavHost(authViewModel = authViewModel)
            }
        }
    }
}
