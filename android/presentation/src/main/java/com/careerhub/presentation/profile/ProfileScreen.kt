package com.careerhub.presentation.profile

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.careerhub.core.components.CareerHubCard
import com.careerhub.core.components.StatusBadge
import com.careerhub.presentation.auth.AuthViewModel

@Composable
fun ProfileScreen(
    authViewModel: AuthViewModel,
    onLoggedOut: () -> Unit,
) {
    val authState by authViewModel.uiState.collectAsState()
    val darkMode by authViewModel.darkMode.collectAsState()
    val user = authState.user

    Column(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Text("Profile & Settings", style = MaterialTheme.typography.headlineMedium)

        CareerHubCard {
            Text(user?.fullName ?: "CareerHub Member", style = MaterialTheme.typography.titleLarge)
            Text(user?.email ?: "", color = MaterialTheme.colorScheme.onSurfaceVariant)
            Spacer(Modifier.height(8.dp))
            StatusBadge(user?.role?.uppercase() ?: "JOB_SEEKER")
        }

        CareerHubCard {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column {
                    Text("Dark Mode", style = MaterialTheme.typography.titleMedium)
                    Text("Switch between light and dark appearance", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Switch(checked = darkMode, onCheckedChange = { authViewModel.toggleDarkMode(it) })
            }
        }

        OutlinedButton(
            onClick = { authViewModel.logout(onLoggedOut) },
            modifier = Modifier.fillMaxWidth().height(50.dp),
        ) {
            Text("Sign Out")
        }
    }
}
