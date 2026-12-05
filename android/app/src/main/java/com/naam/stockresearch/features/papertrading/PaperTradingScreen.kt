package com.naam.stockresearch.features.papertrading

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
class PaperTradingViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _account = MutableStateFlow<Map<String, Any>?>(null)
    val account = _account.asStateFlow()

    fun load() {
        viewModelScope.launch {
            repository.getPaperAccount().onSuccess { _account.value = it }
        }
    }

    fun placeOrder(symbol: String, side: String, qty: Int, price: Double) {
        viewModelScope.launch {
            repository.placePaperOrder(SecurityGuard.sanitizeSymbol(symbol), side, qty, price)
                .onSuccess { load() }
        }
    }
}

@Composable
fun PaperTradingScreen(viewModel: PaperTradingViewModel = hiltViewModel()) {
    val account by viewModel.account.collectAsState()
    var symbol by remember { mutableStateOf("NSE:RELIANCE") }
    var qty by remember { mutableStateOf("10") }
    var price by remember { mutableStateOf("2500") }
    LaunchedEffect(Unit) { viewModel.load() }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Paper Trading (Virtual Capital)", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = symbol, onValueChange = { symbol = it }, label = { Text("Symbol") }, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value = qty, onValueChange = { qty = it }, label = { Text("Qty") }, modifier = Modifier.weight(1f))
            OutlinedTextField(value = price, onValueChange = { price = it }, label = { Text("Price") }, modifier = Modifier.weight(1f))
        }
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { viewModel.placeOrder(symbol, "BUY", qty.toIntOrNull() ?: 1, price.toDoubleOrNull() ?: 100.0) }) { Text("Paper BUY") }
            OutlinedButton(onClick = { viewModel.placeOrder(symbol, "SELL", qty.toIntOrNull() ?: 1, price.toDoubleOrNull() ?: 100.0) }) { Text("Paper SELL") }
        }
        Spacer(Modifier.height(12.dp))
        account?.let { a ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("Cash Balance: ₹${a["cash_balance"]} · Realized P&L: ₹${a["realized_pnl"]}")
                    Text("Positions: ${a["positions"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
