package com.naam.stockresearch.features.ai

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
import com.naam.stockresearch.domain.repository.MarketRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class AiResearchViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _report = MutableStateFlow<Map<String, Any>?>(null)
    val report = _report.asStateFlow()

    private val _loading = MutableStateFlow(false)
    val loading = _loading.asStateFlow()

    fun runResearch(symbol: String, prompt: String) {
        viewModelScope.launch {
            _loading.value = true
            repository.runAiResearch(symbol, prompt).onSuccess { _report.value = it }
            _loading.value = false
        }
    }
}

@Composable
fun AiResearchScreen(viewModel: AiResearchViewModel = hiltViewModel()) {
    val report by viewModel.report.collectAsState()
    val loading by viewModel.loading.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }
    var prompt by remember { mutableStateOf("Run multi-agent technical, risk & news research") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp).verticalScroll(rememberScrollState())) {
        Text("Agentic AI Research", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it.uppercase() }, label = { Text("Symbol") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = prompt, onValueChange = { prompt = it }, label = { Text("Research Prompt") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        Button(onClick = { viewModel.runResearch(symbol, prompt) }, enabled = !loading, modifier = Modifier.fillMaxWidth()) {
            Text(if (loading) "Running Agents..." else "Generate 34-Section Report")
        }
        Spacer(Modifier.height(12.dp))
        report?.let { r ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Research Score: ${r["31_research_score"]} · Risk Score: ${r["32_risk_score"]}", style = MaterialTheme.typography.titleSmall)
                    Spacer(Modifier.height(4.dp))
                    Text("Bullish: ${r["21_bullish_case"]}", style = MaterialTheme.typography.bodySmall)
                    Text("Bearish: ${r["22_bearish_case"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
