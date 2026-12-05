package com.naam.stockresearch.features.watchlists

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
import com.naam.stockresearch.domain.repository.MarketRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class WatchlistsViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _items = MutableStateFlow<List<Map<String, Any>>>(emptyList())
    val items = _items.asStateFlow()

    fun load() {
        viewModelScope.launch {
            repository.getWatchlists().onSuccess { _items.value = it }
        }
    }

    fun create(name: String, symbolsCsv: String) {
        val list = symbolsCsv.split(",").map { it.trim().uppercase() }.filter { it.isNotEmpty() }
        viewModelScope.launch {
            repository.createWatchlist(name, list).onSuccess { load() }
        }
    }
}

@Composable
fun WatchlistsScreen(viewModel: WatchlistsViewModel = hiltViewModel()) {
    val items by viewModel.items.collectAsState()
    var name by remember { mutableStateOf("Nifty Focus") }
    var symbols by remember { mutableStateOf("NSE:RELIANCE, NSE:TCS") }
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Watchlists", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("Watchlist Name") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value = symbols, onValueChange = { symbols = it }, label = { Text("Symbols (comma-separated)") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.create(name, symbols) }, modifier = Modifier.fillMaxWidth()) { Text("Create Watchlist") }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(items) { wl ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text(wl["name"]?.toString() ?: "", style = MaterialTheme.typography.titleSmall)
                        Text("${wl["symbols"]}", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
