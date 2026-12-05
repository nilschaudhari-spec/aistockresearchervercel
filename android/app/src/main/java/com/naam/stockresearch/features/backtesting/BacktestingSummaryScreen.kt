package com.naam.stockresearch.features.backtesting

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
class BacktestingViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _latest = MutableStateFlow<Map<String, Any>?>(null)
    val latest = _latest.asStateFlow()

    private val _history = MutableStateFlow<List<Map<String, Any>>>(emptyList())
    val history = _history.asStateFlow()

    fun run(symbol: String) {
        viewModelScope.launch {
            repository.runBacktest(SecurityGuard.sanitizeSymbol(symbol)).onSuccess { _latest.value = it }
            loadHistory()
        }
    }

    fun loadHistory() {
        viewModelScope.launch {
            repository.getBacktestHistory().onSuccess { _history.value = it }
        }
    }
}

@Composable
fun BacktestingSummaryScreen(viewModel: BacktestingViewModel = hiltViewModel()) {
    val latest by viewModel.latest.collectAsState()
    val history by viewModel.history.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }
    LaunchedEffect(Unit) { viewModel.loadHistory() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Backtesting Summaries", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value = symbol, onValueChange = { symbol = it }, modifier = Modifier.weight(1f))
            Button(onClick = { viewModel.run(symbol) }) { Text("Run Backtest") }
        }
        latest?.let { l ->
            Spacer(Modifier.height(8.dp))
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Latest Metrics: ${l["metrics"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(history) { h ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text("${h["canonical_symbol"]} (${h["timeframe"]})", style = MaterialTheme.typography.titleSmall)
                        Text("Return: ${h["total_return_pct"]}% · Sharpe: ${h["sharpe_ratio"]} · MaxDD: ${h["max_drawdown_pct"]}%", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
