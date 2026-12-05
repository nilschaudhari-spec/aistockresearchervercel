package com.naam.stockresearch.features.risk

import androidx.compose.foundation.layout.*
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
class RiskViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _result = MutableStateFlow<Map<String, Any>?>(null)
    val result = _result.asStateFlow()

    fun evaluate(symbol: String, entry: Double, stop: Double, target: Double) {
        viewModelScope.launch {
            repository.evaluateRisk(SecurityGuard.sanitizeSymbol(symbol), entry, stop, target)
                .onSuccess { _result.value = it }
        }
    }
}

@Composable
fun RiskScreen(viewModel: RiskViewModel = hiltViewModel()) {
    val result by viewModel.result.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }
    var entry by remember { mutableStateOf("2500") }
    var stop by remember { mutableStateOf("2425") }
    var target by remember { mutableStateOf("2700") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Independent Risk Engine", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it }, label = { Text("Symbol") }, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value = entry, onValueChange = { entry = it }, label = { Text("Entry") }, modifier = Modifier.weight(1f))
            OutlinedTextField(value = stop, onValueChange = { stop = it }, label = { Text("Stop") }, modifier = Modifier.weight(1f))
            OutlinedTextField(value = target, onValueChange = { target = it }, label = { Text("Target") }, modifier = Modifier.weight(1f))
        }
        Spacer(Modifier.height(8.dp))
        Button(
            onClick = {
                viewModel.evaluate(
                    symbol,
                    entry.toDoubleOrNull() ?: 2500.0,
                    stop.toDoubleOrNull() ?: 2425.0,
                    target.toDoubleOrNull() ?: 2700.0
                )
            },
            modifier = Modifier.fillMaxWidth()
        ) { Text("Evaluate Trade Risk") }
        Spacer(Modifier.height(12.dp))
        result?.let { r ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Approved: ${r["approved"]} · Risk Score: ${r["risk_score"]}")
                    Text("R:R = ${r["risk_to_reward"]} · Sizing: ${r["position_sizing"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
