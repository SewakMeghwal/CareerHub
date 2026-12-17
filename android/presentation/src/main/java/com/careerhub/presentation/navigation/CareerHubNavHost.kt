package com.careerhub.presentation.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.careerhub.presentation.auth.*
import com.careerhub.presentation.dashboard.DashboardScreen
import com.careerhub.presentation.jobs.JobDetailScreen
import com.careerhub.presentation.jobs.JobsScreen
import com.careerhub.presentation.learning.LearningScreen
import com.careerhub.presentation.practice.PracticeScreen
import com.careerhub.presentation.profile.ProfileScreen

@Composable
fun CareerHubNavHost(authViewModel: AuthViewModel = hiltViewModel()) {
    val navController = rememberNavController()
    val backStack by navController.currentBackStackEntryAsState()
    val currentRoute = backStack?.destination?.route

    val bottomRoutes = listOf("dashboard", "jobs", "learn", "practice", "profile")
    val showBottomBar = currentRoute in bottomRoutes

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                NavigationBar {
                    NavigationBarItem(
                        selected = currentRoute == "dashboard",
                        onClick = { navController.navigate("dashboard") { launchSingleTop = true } },
                        icon = { Icon(Icons.Outlined.Home, contentDescription = "Home") },
                        label = { Text("Home") },
                    )
                    NavigationBarItem(
                        selected = currentRoute == "jobs",
                        onClick = { navController.navigate("jobs") { launchSingleTop = true } },
                        icon = { Icon(Icons.Outlined.WorkOutline, contentDescription = "Jobs") },
                        label = { Text("Jobs") },
                    )
                    NavigationBarItem(
                        selected = currentRoute == "learn",
                        onClick = { navController.navigate("learn") { launchSingleTop = true } },
                        icon = { Icon(Icons.Outlined.School, contentDescription = "Learn") },
                        label = { Text("Learn") },
                    )
                    NavigationBarItem(
                        selected = currentRoute == "practice",
                        onClick = { navController.navigate("practice") { launchSingleTop = true } },
                        icon = { Icon(Icons.Outlined.Psychology, contentDescription = "Practice") },
                        label = { Text("Practice") },
                    )
                    NavigationBarItem(
                        selected = currentRoute == "profile",
                        onClick = { navController.navigate("profile") { launchSingleTop = true } },
                        icon = { Icon(Icons.Outlined.PersonOutline, contentDescription = "Profile") },
                        label = { Text("Profile") },
                    )
                }
            }
        }
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = "splash",
            modifier = Modifier.padding(padding),
        ) {
            composable("splash") {
                SplashScreen(
                    viewModel = authViewModel,
                    onAuthenticated = { navController.navigate("dashboard") { popUpTo("splash") { inclusive = true } } },
                    onUnauthenticated = { navController.navigate("welcome") { popUpTo("splash") { inclusive = true } } },
                )
            }
            composable("welcome") {
                WelcomeScreen(
                    onLogin = { navController.navigate("login") },
                    onSignUp = { navController.navigate("signup") },
                )
            }
            composable("login") {
                LoginScreen(
                    viewModel = authViewModel,
                    onSuccess = { navController.navigate("dashboard") { popUpTo("welcome") { inclusive = true } } },
                    onSignUp = { navController.navigate("signup") },
                )
            }
            composable("signup") {
                SignUpScreen(
                    viewModel = authViewModel,
                    onSuccess = { navController.navigate("dashboard") { popUpTo("welcome") { inclusive = true } } },
                    onLogin = { navController.navigate("login") },
                )
            }
            composable("dashboard") {
                DashboardScreen(
                    onJobClick = { id -> navController.navigate("job/$id") },
                    onOpenPractice = { navController.navigate("practice") },
                )
            }
            composable("jobs") {
                JobsScreen(onJobClick = { id -> navController.navigate("job/$id") })
            }
            composable("job/{id}") { entry ->
                val id = entry.arguments?.getString("id") ?: return@composable
                JobDetailScreen(jobId = id)
            }
            composable("learn") { LearningScreen() }
            composable("practice") { PracticeScreen() }
            composable("profile") {
                ProfileScreen(
                    authViewModel = authViewModel,
                    onLoggedOut = { navController.navigate("welcome") { popUpTo(0) { inclusive = true } } },
                )
            }
        }
    }
}
