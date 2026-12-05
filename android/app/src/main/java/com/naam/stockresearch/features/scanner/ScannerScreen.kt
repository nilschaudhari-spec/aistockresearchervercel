package com.naam.stockresearch.features.scanner

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.hilt.navigation.compose.hiltViewModel
import com.naam.stockresearch.domain.model.ScanSignal
import com.naam.stockresearch.domain.usecase.RunScannerUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class ScannerViewModel @Inject constructor(
    private val runScannerUseCase: RunScannerUseCase
) : ViewModel() {
    private val _signals = MutableStateFlow<List<ScanSignal>>(emptyList())
    val signals = _signals.asStateFlow()

    fun run(profileId: String? = null) {
        viewModelScope.launch {
            runScannerUseCase(profileId).onSuccess { _signals.value = it }
        }
    }
}

@Composable
fun ScannerScreen(viewModel: ScannerViewModel = hiltViewModel()) {
    val signals by viewModel.signals.collectAsState()
    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("NSE / BSE / MCX Scanner", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.run() }) { Text("Run Market Scan") }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(signals) { s ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text("${s.canonicalSymbol} · ₹${s.price}", style = MaterialTheme.typography.titleSmall)
                        Text("Trend: ${s.trend} · Score: ${s.researchScore} · ${s.trigger}", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
