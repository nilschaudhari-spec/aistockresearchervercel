package com.naam.stockresearch.features.alerts

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.naam.stockresearch.core.security.SecurityGuard
import com.naam.stockresearch.domain.repository.MarketRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class AlertsViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _alerts = MutableStateFlow<List<Map<String, Any>>>(emptyList())
    val alerts = _alerts.asStateFlow()

    fun load() {
        viewModelScope.launch {
            repository.getAlerts().onSuccess { _alerts.value = it }
        }
    }

    fun create(symbol: String, threshold: Double) {
        viewModelScope.launch {
            repository.createAlert(SecurityGuard.sanitizeSymbol(symbol), threshold).onSuccess { load() }
        }
    }
}

@Composable
fun AlertsScreen(viewModel: AlertsViewModel = hiltViewModel()) {
    val alerts by viewModel.alerts.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }
    var threshold by remember { mutableStateOf("2600") }
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Alerts & Notifications", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value = symbol, onValueChange = { symbol = it }, label = { Text("Symbol") }, modifier = Modifier.weight(1f))
            OutlinedTextField(value = threshold, onValueChange = { threshold = it }, label = { Text("Price") }, modifier = Modifier.weight(1f))
        }
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.create(symbol, threshold.toDoubleOrNull() ?: 2600.0) }, modifier = Modifier.fillMaxWidth()) {
            Text("Create Price Alert")
        }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(alerts) { a ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text("${a["canonical_symbol"]} · ${a["alert_type"]} @ ${a["threshold"]}", style = MaterialTheme.typography.titleSmall)
                        Text("Cooldown: ${a["cooldown_minutes"]}m", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
