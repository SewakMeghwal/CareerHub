package com.careerhub.core.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

val BrandBlue = Color(0xFF2C557D)
val BrandBlueLight = Color(0xFF356899)
val IndigoPrimary = BrandBlue
val PurpleSecondary = BrandBlueLight
val LightBackground = Color(0xFFFAFAFD)
val WhiteCard = Color(0xFFFFFFFF)
val DarkNavy = Color(0xFF0D0D26)
val MutedText = Color(0xFF95969D)
val SearchGray = Color(0xFFF2F2F3)
val ArcGray = Color(0xFFE4E7EC)
val PastelPink = Color(0xFFFFEBF0)
val PastelBlue = Color(0xFFEBF3FF)
val SuccessGreen = Color(0xFF16A34A)
val WarningAmber = Color(0xFFF59E0B)
val ErrorRed = Color(0xFFEF4444)

private val LightColors = lightColorScheme(
    primary = BrandBlue,
    onPrimary = Color.White,
    secondary = BrandBlueLight,
    onSecondary = Color.White,
    background = LightBackground,
    onBackground = DarkNavy,
    surface = WhiteCard,
    onSurface = DarkNavy,
    surfaceVariant = SearchGray,
    onSurfaceVariant = MutedText,
    error = ErrorRed,
)

private val DarkColors = darkColorScheme(
    primary = Color(0xFF4B7BB0),
    onPrimary = Color.White,
    secondary = BrandBlueLight,
    onSecondary = Color.White,
    background = Color(0xFF0B1120),
    onBackground = Color(0xFFF8FAFC),
    surface = Color(0xFF111827),
    onSurface = Color(0xFFF8FAFC),
    surfaceVariant = Color(0xFF1E293B),
    onSurfaceVariant = Color(0xFF94A3B8),
    error = ErrorRed,
)

val CareerHubTypography = Typography(
    headlineMedium = TextStyle(fontWeight = FontWeight.Bold, fontSize = 24.sp, lineHeight = 32.sp),
    titleLarge = TextStyle(fontWeight = FontWeight.Bold, fontSize = 20.sp, lineHeight = 28.sp),
    titleMedium = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 16.sp, lineHeight = 24.sp),
    bodyLarge = TextStyle(fontWeight = FontWeight.Normal, fontSize = 15.sp, lineHeight = 22.sp),
    bodyMedium = TextStyle(fontWeight = FontWeight.Normal, fontSize = 14.sp, lineHeight = 20.sp),
    labelMedium = TextStyle(fontWeight = FontWeight.Medium, fontSize = 12.sp, lineHeight = 16.sp),
)

val CareerHubShapes = Shapes(
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(16.dp),
    large = RoundedCornerShape(24.dp),
)

@Composable
fun CareerHubTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColors else LightColors,
        typography = CareerHubTypography,
        shapes = CareerHubShapes,
        content = content,
    )
}
