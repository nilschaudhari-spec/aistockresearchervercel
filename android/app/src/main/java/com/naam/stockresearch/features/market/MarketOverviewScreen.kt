package com.naam.stockresearch.features.market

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
import com.naam.stockresearch.domain.model.MarketInstrument
import com.naam.stockresearch.domain.repository.MarketRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class MarketOverviewViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _instruments = MutableStateFlow<List<MarketInstrument>>(emptyList())
    val instruments = _instruments.asStateFlow()

    private val _regime = MutableStateFlow<Map<String, Any>>(emptyMap())
    val regime = _regime.asStateFlow()

    fun load(exchange: String? = null) {
        viewModelScope.launch {
            repository.loadInstruments(exchange).onSuccess { _instruments.value = it }
            repository.getMarketRegime().onSuccess { _regime.value = it }
        }
    }
}

@Composable
fun MarketOverviewScreen(viewModel: MarketOverviewViewModel = hiltViewModel()) {
    val instruments by viewModel.instruments.collectAsState()
    val regime by viewModel.regime.collectAsState()
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Indian Market Overview", style = MaterialTheme.typography.titleLarge)
        Text("Regime: ${regime["regime"] ?: "Not loaded"}", style = MaterialTheme.typography.bodySmall)
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf(null, "NSE", "BSE", "MCX").forEach { ex ->
                OutlinedButton(onClick = { viewModel.load(ex) }) { Text(ex ?: "All") }
            }
        }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(instruments) { inst ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text("${inst.canonicalSymbol} (${inst.instrumentType})", style = MaterialTheme.typography.titleSmall)
                        Text("${inst.name} · ${inst.sector}", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
