package com.naam.stockresearch.features.settings

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.naam.stockresearch.core.security.SecurityGuard

@Composable
fun SettingsScreen() {
    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Settings & Safety", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        Text("Live Trading Enabled: ${SecurityGuard.LIVE_TRADING_ENABLED}")
        Text("Paper Trading Enabled: ${SecurityGuard.PAPER_TRADING_ENABLED}")
    }
}
