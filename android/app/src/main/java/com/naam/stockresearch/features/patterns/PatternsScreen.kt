package com.naam.stockresearch.features.patterns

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
class PatternsViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _result = MutableStateFlow<Map<String, Any>?>(null)
    val result = _result.asStateFlow()

    fun detect(rawSymbol: String) {
        viewModelScope.launch {
            repository.getPatterns(SecurityGuard.sanitizeSymbol(rawSymbol)).onSuccess { _result.value = it }
        }
    }
}

@Composable
fun PatternsScreen(viewModel: PatternsViewModel = hiltViewModel()) {
    val result by viewModel.result.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Candlestick, Chart & Breakout Patterns", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.detect(symbol) }, modifier = Modifier.fillMaxWidth()) { Text("Scan Patterns") }
        Spacer(Modifier.height(12.dp))
        result?.let { r ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Dominant Bias: ${r["dominant_bias"]} · Score: ${r["pattern_score"]}")
                    Text("Candlestick: ${r["candlestick_patterns"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Breakouts: ${r["breakouts"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
