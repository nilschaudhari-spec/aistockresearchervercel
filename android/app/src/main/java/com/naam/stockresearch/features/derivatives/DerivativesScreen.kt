package com.naam.stockresearch.features.derivatives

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
class DerivativesViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {
    private val _greeks = MutableStateFlow<Map<String, Any>?>(null)
    val greeks = _greeks.asStateFlow()

    fun compute(spot: Double, strike: Double, optionType: String) {
        viewModelScope.launch {
            repository.computeGreeks(spot, strike, optionType).onSuccess { _greeks.value = it }
        }
    }
}

@Composable
fun DerivativesScreen(viewModel: DerivativesViewModel = hiltViewModel()) {
    val greeks by viewModel.greeks.collectAsState()
    var spot by remember { mutableStateOf("24500") }
    var strike by remember { mutableStateOf("24500") }
    var optType by remember { mutableStateOf("CE") }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("Derivatives & Option Greeks", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(value = spot, onValueChange = { spot = it }, label = { Text("Spot") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value = strike, onValueChange = { strike = it }, label = { Text("Strike") }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { optType = "CE"; viewModel.compute(spot.toDoubleOrNull() ?: 24500.0, strike.toDoubleOrNull() ?: 24500.0, "CE") }) { Text("Call (CE)") }
            Button(onClick = { optType = "PE"; viewModel.compute(spot.toDoubleOrNull() ?: 24500.0, strike.toDoubleOrNull() ?: 24500.0, "PE") }) { Text("Put (PE)") }
        }
        Spacer(Modifier.height(12.dp))
        greeks?.let { g ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("$optType Fair Price: ₹${g["theoretical_price"]}")
                    Text("Delta: ${g["delta"]} · Gamma: ${g["gamma"]} · Theta: ${g["theta_daily"]} · Vega: ${g["vega"]}", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
