package com.naam.stockresearch.features.research

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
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
class StockResearchViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _technicals = MutableStateFlow<Map<String, Any>?>(null)
    val technicals = _technicals.asStateFlow()
    private val _error = MutableStateFlow<String?>(null)
    val error = _error.asStateFlow()

    fun load(rawSymbol: String) {
        val symbol = SecurityGuard.sanitizeSymbol(rawSymbol)
        viewModelScope.launch {
            _error.value = null
            repository.getTechnicals(symbol)
                .onSuccess { _technicals.value = it }
                .onFailure { _error.value = it.message }
        }
    }
}

@Composable
fun StockResearchScreen(viewModel: StockResearchViewModel = hiltViewModel()) {
    val tech by viewModel.technicals.collectAsState()
    val error by viewModel.error.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp).verticalScroll(rememberScrollState())) {
        Text("Stock Technical Research", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it }, label = { Text("Canonical Symbol") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.load(symbol) }, modifier = Modifier.fillMaxWidth()) { Text("Analyze Symbol") }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        tech?.let { data ->
            Spacer(Modifier.height(12.dp))
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Trend: ${data["trend"]} · Score: ${data["technical_score"]}", style = MaterialTheme.typography.titleSmall)
                    Text("Last Close: ₹${data["last_close"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Supports: ${data["support_levels"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Resistances: ${data["resistance_levels"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
