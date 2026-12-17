package com.careerhub.core.util

import java.text.NumberFormat
import java.util.Locale

sealed interface Resource<out T> {
    data object Loading : Resource<Nothing>
    data class Success<T>(val data: T) : Resource<T>
    data class Error(val message: String) : Resource<Nothing>
}

fun formatInrSalary(minSalary: Int?, maxSalary: Int?): String {
    val formatter = NumberFormat.getCurrencyInstance(Locale("en", "IN")).apply {
        maximumFractionDigits = 0
    }
    return when {
        minSalary != null && maxSalary != null -> "${formatter.format(minSalary)} - ${formatter.format(maxSalary)}"
        minSalary != null -> "From ${formatter.format(minSalary)}"
        maxSalary != null -> "Up to ${formatter.format(maxSalary)}"
        else -> "Not disclosed"
    }
}
