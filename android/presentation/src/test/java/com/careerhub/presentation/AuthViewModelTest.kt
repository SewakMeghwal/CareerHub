package com.careerhub.presentation

import com.careerhub.core.util.Resource
import com.careerhub.domain.model.User
import com.careerhub.domain.repository.AuthRepository
import com.careerhub.presentation.auth.AuthViewModel
import io.mockk.coEvery
import io.mockk.every
import io.mockk.mockk
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class AuthViewModelTest {
    private val dispatcher = StandardTestDispatcher()

    @Before
    fun setup() { Dispatchers.setMain(dispatcher) }

    @After
    fun tearDown() { Dispatchers.resetMain() }

    @Test
    fun `login updates uiState with authenticated user`() = runTest {
        val repo = mockk<AuthRepository>()
        every { repo.observeDarkMode() } returns flowOf(false)
        val user = User("1", "seeker@careerhub.in", "Aarav", "job_seeker", true, 80, true)
        coEvery { repo.login("seeker@careerhub.in", "CareerHub@123") } returns Resource.Success(user)

        val vm = AuthViewModel(repo)
        var navigated = false
        vm.login("seeker@careerhub.in", "CareerHub@123") { navigated = true }
        advanceUntilIdle()

        assertEquals(user, vm.uiState.value.user)
        assertEquals(true, navigated)
    }
}
