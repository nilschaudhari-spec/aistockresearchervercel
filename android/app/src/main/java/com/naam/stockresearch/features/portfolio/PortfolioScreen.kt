package com.naam.stockresearch.features.portfolio

import androidx.compose.foundation.layout.*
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
class PortfolioViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _snapshot = MutableStateFlow<Map<String, Any>?>(null)
    val snapshot = _snapshot.asStateFlow()

    fun load() {
        viewModelScope.launch {
            repository.getPortfolioSnapshot().onSuccess { _snapshot.value = it }
        }
    }
}

@Composable
fun PortfolioScreen(viewModel: PortfolioViewModel = hiltViewModel()) {
    val snapshot by viewModel.snapshot.collectAsState()
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Portfolio Analytics (Read-Only)", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.load() }) { Text("Refresh Portfolio") }
        Spacer(Modifier.height(12.dp))
        snapshot?.let { s ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Portfolio: ${s["name"] ?: s["message"] ?: "Summary"}")
                    Text("Performance: ${s["performance"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Allocation: ${s["allocation"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Risk: ${s["risk"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
