package com.naam.stockresearch.features.dashboard

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel

@Composable
fun DashboardScreen(
    onNavigate: (String) -> Unit,
    viewModel: DashboardViewModel = hiltViewModel()
) {
    val ui by viewModel.state.collectAsState()
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Indian Market AI Researcher", style = MaterialTheme.typography.headlineSmall)
        Text(ui.statusMessage, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary)
        Spacer(Modifier.height(10.dp))

        if (!ui.isLoggedIn) {
            OutlinedTextField(value = email, onValueChange = { email = it }, label = { Text("Email") }, modifier = Modifier.fillMaxWidth())
            Spacer(Modifier.height(6.dp))
            OutlinedTextField(value = password, onValueChange = { password = it }, label = { Text("Password") }, modifier = Modifier.fillMaxWidth())
            Spacer(Modifier.height(8.dp))
            Button(onClick = { viewModel.login(email, password) }, modifier = Modifier.fillMaxWidth()) {
                Text("Sign In to Backend")
            }
            ui.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }

        Spacer(Modifier.height(10.dp))
        Row(
            modifier = Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            listOf(
                "market" to "Market",
                "scanner" to "Scanner",
                "research" to "Technicals",
                "charts" to "Charts",
                "patterns" to "Patterns",
                "ai" to "AI Research",
                "news" to "News",
                "fundamentals" to "Fundamentals",
                "derivatives" to "Derivatives",
                "portfolio" to "Portfolio",
                "risk" to "Risk",
                "backtesting" to "Backtest",
                "papertrading" to "Paper Trade",
                "journal" to "Journal",
                "watchlists" to "Watchlists",
                "alerts" to "Alerts",
                "settings" to "Settings",
            ).forEach { (route, label) ->
                OutlinedButton(onClick = { onNavigate(route) }) { Text(label) }
            }
        }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(ui.instruments) { inst ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text("${inst.canonicalSymbol} · ${inst.sector}", style = MaterialTheme.typography.titleSmall)
                        Text(inst.name, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
