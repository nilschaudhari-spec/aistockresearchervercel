package com.naam.stockresearch.features.fundamentals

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
class FundamentalsViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _data = MutableStateFlow<Map<String, Any>?>(null)
    val data = _data.asStateFlow()
    private val _error = MutableStateFlow<String?>(null)
    val error = _error.asStateFlow()

    fun load(rawSymbol: String) {
        viewModelScope.launch {
            _error.value = null
            repository.getFundamentals(SecurityGuard.sanitizeSymbol(rawSymbol))
                .onSuccess { _data.value = it }
                .onFailure { _error.value = it.message }
        }
    }
}

@Composable
fun FundamentalsScreen(viewModel: FundamentalsViewModel = hiltViewModel()) {
    val data by viewModel.data.collectAsState()
    val error by viewModel.error.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Fundamental Analysis", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.load(symbol) }, modifier = Modifier.fillMaxWidth()) { Text("Load Fundamentals") }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        data?.let { d ->
            Spacer(Modifier.height(12.dp))
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Fundamental Score: ${d["fundamental_score"]}")
                    Text("Ratios: ${d["ratios"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Valuation: ${d["valuation"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
