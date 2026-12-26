package com.careerhub.presentation.auth

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.WorkOutline
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.careerhub.core.components.CareerHubButton
import com.careerhub.core.theme.*

@Composable
fun SplashScreen(
    viewModel: AuthViewModel,
    onAuthenticated: () -> Unit,
    onUnauthenticated: () -> Unit,
) {
    LaunchedEffect(Unit) {
        viewModel.checkSession(onAuthenticated, onUnauthenticated)
    }
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(BrandBlue),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Surface(shape = CircleShape, color = Color.White.copy(alpha = 0.16f), modifier = Modifier.size(84.dp)) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(Icons.Outlined.WorkOutline, contentDescription = null, tint = Color.White, modifier = Modifier.size(42.dp))
                }
            }
            Spacer(Modifier.height(18.dp))
            Text("CareerHub", color = Color.White, fontSize = 34.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(6.dp))
            Text("One Platform. Every Career Opportunity.", color = Color.White.copy(alpha = 0.85f))
            Spacer(Modifier.height(28.dp))
            CircularProgressIndicator(color = Color.White, strokeWidth = 2.5.dp)
        }
    }
}

private data class OnboardingPage(val title: String, val subtitle: String)

@Composable
fun WelcomeScreen(onLogin: () -> Unit, onSignUp: () -> Unit) {
    val pages = listOf(
        OnboardingPage("Search your dream job fast and ease", "Figure out your top five priorities — whether it is company culture, salary or a specific job position."),
        OnboardingPage("Apply to best jobs", "You can apply to your desirable jobs very quickly and easily with ease."),
        OnboardingPage("Make your career", "We help you find your dream job based on your skillset, location & demand."),
    )
    var page by remember { mutableIntStateOf(0) }

    Column(modifier = Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background)) {
        // Curved top arc header matching Jôbizz onboarding
        Box(modifier = Modifier.fillMaxWidth().height(230.dp), contentAlignment = Alignment.Center) {
            Canvas(modifier = Modifier.fillMaxSize()) {
                val path = Path().apply {
                    moveTo(0f, 0f)
                    lineTo(size.width, 0f)
                    lineTo(size.width, size.height * 0.72f)
                    quadraticTo(size.width / 2f, size.height * 1.05f, 0f, size.height * 0.72f)
                    close()
                }
                drawPath(path, color = ArcGray)
            }
            Surface(shape = CircleShape, color = BrandBlue, modifier = Modifier.size(88.dp)) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(Icons.Outlined.WorkOutline, contentDescription = null, tint = Color.White, modifier = Modifier.size(44.dp))
                }
            }
        }

        Column(
            modifier = Modifier.weight(1f).padding(horizontal = 28.dp, vertical = 16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.SpaceBetween,
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text(pages[page].title, style = MaterialTheme.typography.headlineMedium, textAlign = TextAlign.Center)
                Spacer(Modifier.height(12.dp))
                Text(
                    pages[page].subtitle,
                    style = MaterialTheme.typography.bodyLarge,
                    color = MutedText,
                    textAlign = TextAlign.Center,
                )
                Spacer(Modifier.height(24.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    pages.indices.forEach { idx ->
                        Box(
                            modifier = Modifier
                                .height(8.dp)
                                .width(if (idx == page) 24.dp else 8.dp)
                                .background(if (idx == page) BrandBlue else ArcGray, RoundedCornerShape(50))
                        )
                    }
                }
            }

            Column(verticalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    TextButton(onClick = onLogin) { Text("Skip", color = MutedText) }
                    CareerHubButton(
                        text = if (page < pages.lastIndex) "Next" else "Explore",
                        onClick = {
                            if (page < pages.lastIndex) page++ else onSignUp()
                        },
                        modifier = Modifier.width(140.dp),
                    )
                }
                TextButton(onClick = onLogin, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                    Text("Already have an account? Log in", color = BrandBlue)
                }
            }
        }
    }
}

@Composable
fun LoginScreen(
    viewModel: AuthViewModel,
    onSuccess: () -> Unit,
    onSignUp: () -> Unit,
) {
    val state by viewModel.uiState.collectAsState()
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

    Column(
        modifier = Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).padding(24.dp),
        verticalArrangement = Arrangement.Center,
    ) {
        Text("CareerHub", color = BrandBlue, fontWeight = FontWeight.Bold, fontSize = 22.sp)
        Spacer(Modifier.height(8.dp))
        Text("Welcome Back 👋", style = MaterialTheme.typography.headlineMedium)
        Text("Let's log in. Apply to jobs!", color = MutedText)
        Spacer(Modifier.height(24.dp))

        OutlinedTextField(
            value = email,
            onValueChange = { email = it },
            label = { Text("E-mail") },
            shape = RoundedCornerShape(12.dp),
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
        )
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            value = password,
            onValueChange = { password = it },
            label = { Text("Password") },
            visualTransformation = PasswordVisualTransformation(),
            shape = RoundedCornerShape(12.dp),
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
        )
        state.error?.let {
            Spacer(Modifier.height(10.dp))
            Text(it, color = ErrorRed, style = MaterialTheme.typography.bodyMedium)
        }
        Spacer(Modifier.height(20.dp))
        CareerHubButton(
            text = "Log in",
            loading = state.loading,
            onClick = { viewModel.login(email, password, onSuccess) },
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(12.dp))
        TextButton(onClick = onSignUp, modifier = Modifier.align(Alignment.CenterHorizontally)) {
            Text("Haven't an account? Register", color = BrandBlue)
        }
    }
}

@Composable
fun SignUpScreen(
    viewModel: AuthViewModel,
    onSuccess: () -> Unit,
    onLogin: () -> Unit,
) {
    val state by viewModel.uiState.collectAsState()
    var fullName by remember { mutableStateOf("") }
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var role by remember { mutableStateOf("job_seeker") }

    Column(
        modifier = Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).padding(24.dp),
        verticalArrangement = Arrangement.Center,
    ) {
        Text("CareerHub", color = BrandBlue, fontWeight = FontWeight.Bold, fontSize = 22.sp)
        Spacer(Modifier.height(8.dp))
        Text("Registration 👍", style = MaterialTheme.typography.headlineMedium)
        Text("Let's Register. Apply to jobs!", color = MutedText)
        Spacer(Modifier.height(20.dp))

        OutlinedTextField(value = fullName, onValueChange = { fullName = it }, label = { Text("Full Name") }, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth(), singleLine = true)
        Spacer(Modifier.height(10.dp))
        OutlinedTextField(value = email, onValueChange = { email = it }, label = { Text("E-mail") }, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth(), singleLine = true)
        Spacer(Modifier.height(10.dp))
        OutlinedTextField(value = password, onValueChange = { password = it }, label = { Text("Password (min 8 chars)") }, visualTransformation = PasswordVisualTransformation(), shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth(), singleLine = true)
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(selected = role == "job_seeker", onClick = { role = "job_seeker" }, label = { Text("Job Seeker") })
            FilterChip(selected = role == "recruiter", onClick = { role = "recruiter" }, label = { Text("Recruiter") })
        }
        state.error?.let {
            Spacer(Modifier.height(8.dp))
            Text(it, color = ErrorRed, style = MaterialTheme.typography.bodyMedium)
        }
        Spacer(Modifier.height(16.dp))
        CareerHubButton(
            text = "Register",
            loading = state.loading,
            onClick = { viewModel.register(fullName, email, password, role, onSuccess) },
            modifier = Modifier.fillMaxWidth(),
        )
        TextButton(onClick = onLogin, modifier = Modifier.align(Alignment.CenterHorizontally)) {
            Text("Have an account? Log in", color = BrandBlue)
        }
    }
}
