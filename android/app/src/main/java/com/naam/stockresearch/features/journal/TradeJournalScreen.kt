package com.naam.stockresearch.features.journal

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
class TradeJournalViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _journal = MutableStateFlow<Map<String, Any>?>(null)
    val journal = _journal.asStateFlow()

    fun load() {
        viewModelScope.launch {
            repository.getJournal().onSuccess { _journal.value = it }
        }
    }

    fun addEntry(symbol: String, entry: Double, exit: Double?, qty: Int) {
        viewModelScope.launch {
            repository.addJournalEntry(SecurityGuard.sanitizeSymbol(symbol), entry, exit, qty)
                .onSuccess { load() }
        }
    }
}

@Composable
fun TradeJournalScreen(viewModel: TradeJournalViewModel = hiltViewModel()) {
    val journal by viewModel.journal.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }
    var entry by remember { mutableStateOf("2500") }
    var exit by remember { mutableStateOf("2580") }
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Trade Journal & Analytics", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it }, label = { Text("Symbol") }, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value = entry, onValueChange = { entry = it }, label = { Text("Entry") }, modifier = Modifier.weight(1f))
            OutlinedTextField(value = exit, onValueChange = { exit = it }, label = { Text("Exit") }, modifier = Modifier.weight(1f))
        }
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.addEntry(symbol, entry.toDoubleOrNull() ?: 100.0, exit.toDoubleOrNull(), 10) }, modifier = Modifier.fillMaxWidth()) {
            Text("Log Journal Entry")
        }
        Spacer(Modifier.height(12.dp))
        journal?.let { j ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Performance: ${j["performance"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Behavioral: ${j["behavioral"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
