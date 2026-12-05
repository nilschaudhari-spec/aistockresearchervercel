package com.naam.stockresearch.features.news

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
class NewsViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _articles = MutableStateFlow<List<Map<String, Any>>>(emptyList())
    val articles = _articles.asStateFlow()

    fun load(symbol: String? = null) {
        viewModelScope.launch {
            repository.getNews(symbol?.takeIf { it.isNotBlank() }).onSuccess { res ->
                @Suppress("UNCHECKED_CAST")
                _articles.value = (res["articles"] as? List<Map<String, Any>>) ?: emptyList()
            }
        }
    }
}

@Composable
fun NewsScreen(viewModel: NewsViewModel = hiltViewModel()) {
    val articles by viewModel.articles.collectAsState()
    var symbol by remember { mutableStateOf("") }
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("News Intelligence", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value = symbol, onValueChange = { symbol = it.uppercase() }, label = { Text("Filter Symbol") }, modifier = Modifier.weight(1f))
            Button(onClick = { viewModel.load(symbol) }) { Text("Filter") }
        }
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(articles) { art ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text(art["title"]?.toString() ?: "", style = MaterialTheme.typography.titleSmall)
                        Text("${art["source"]} · ${art["sentiment_label"]} · Impact ${art["impact_score"]}", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}
