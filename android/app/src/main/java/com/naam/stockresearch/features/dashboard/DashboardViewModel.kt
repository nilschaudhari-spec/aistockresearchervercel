package com.naam.stockresearch.features.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.naam.stockresearch.domain.model.MarketInstrument
import com.naam.stockresearch.domain.model.ScanSignal
import com.naam.stockresearch.domain.repository.MarketRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

data class DashboardUiState(
    val isLoggedIn: Boolean = false,
    val loading: Boolean = false,
    val instruments: List<MarketInstrument> = emptyList(),
    val signals: List<ScanSignal> = emptyList(),
    val statusMessage: String = "Live Trading Disabled · Paper Trading Enabled",
    val error: String? = null
)

@HiltViewModel
class DashboardViewModel @Inject constructor(
    private val repository: MarketRepository
) : ViewModel() {

    private val _state = MutableStateFlow(DashboardUiState())
    val state: StateFlow<DashboardUiState> = _state.asStateFlow()

    fun login(email: String, password: String) {
        viewModelScope.launch {
            _state.value = _state.value.copy(loading = true, error = null)
            repository.login(email, password)
                .onSuccess {
                    _state.value = _state.value.copy(isLoggedIn = true, loading = false)
                    refresh()
                }
                .onFailure {
                    _state.value = _state.value.copy(loading = false, error = it.message)
                }
        }
    }

    fun refresh() {
        viewModelScope.launch {
            _state.value = _state.value.copy(loading = true, error = null)
            val insts = repository.loadInstruments().getOrDefault(emptyList())
            val scans = repository.runScan().getOrDefault(emptyList())
            _state.value = _state.value.copy(
                loading = false,
                instruments = insts,
                signals = scans
            )
        }
    }
}
