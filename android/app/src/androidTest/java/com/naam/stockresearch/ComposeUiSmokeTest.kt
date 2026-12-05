package com.naam.stockresearch

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import com.naam.stockresearch.core.ui.StockResearchTheme
import com.naam.stockresearch.features.settings.SettingsScreen
import org.junit.Rule
import org.junit.Test

class ComposeUiSmokeTest {
    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun settingsScreenDisplaysSafetyState() {
        composeTestRule.setContent {
            StockResearchTheme {
                SettingsScreen()
            }
        }
        composeTestRule.onNodeWithText("Settings & Safety").assertIsDisplayed()
        composeTestRule.onNodeWithText("Live Trading Enabled: false").assertIsDisplayed()
    }
}
