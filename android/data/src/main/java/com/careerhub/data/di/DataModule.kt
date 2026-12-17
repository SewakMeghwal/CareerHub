package com.careerhub.data.di

import com.careerhub.data.BuildConfig
import com.careerhub.data.local.TokenDataStore
import com.careerhub.data.remote.AuthInterceptor
import com.careerhub.data.remote.CareerHubApi
import com.careerhub.data.repository.*
import com.careerhub.domain.repository.*
import dagger.Binds
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {
    @Provides
    @Singleton
    fun provideOkHttpClient(authInterceptor: AuthInterceptor): OkHttpClient {
        val logger = HttpLoggingInterceptor().apply {
            level = if (BuildConfig.DEBUG) HttpLoggingInterceptor.Level.BODY else HttpLoggingInterceptor.Level.NONE
        }
        return OkHttpClient.Builder()
            .addInterceptor(authInterceptor)
            .addInterceptor(logger)
            .connectTimeout(25, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .build()
    }

    @Provides
    @Singleton
    fun provideRetrofit(client: OkHttpClient): Retrofit =
        Retrofit.Builder()
            .baseUrl(BuildConfig.API_BASE_URL)
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()

    @Provides
    @Singleton
    fun provideCareerHubApi(retrofit: Retrofit): CareerHubApi =
        retrofit.create(CareerHubApi::class.java)
}

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {
    @Binds @Singleton abstract fun bindAuthRepo(impl: AuthRepositoryImpl): AuthRepository
    @Binds @Singleton abstract fun bindProfileRepo(impl: ProfileRepositoryImpl): ProfileRepository
    @Binds @Singleton abstract fun bindJobRepo(impl: JobRepositoryImpl): JobRepository
    @Binds @Singleton abstract fun bindLearningRepo(impl: LearningRepositoryImpl): LearningRepository
    @Binds @Singleton abstract fun bindInterviewRepo(impl: InterviewRepositoryImpl): InterviewRepository
    @Binds @Singleton abstract fun bindResumeRepo(impl: ResumeRepositoryImpl): ResumeRepository
    @Binds @Singleton abstract fun bindCodingRepo(impl: CodingRepositoryImpl): CodingRepository
    @Binds @Singleton abstract fun bindDashboardRepo(impl: DashboardRepositoryImpl): DashboardRepository
}
