package com.naam.stockresearch.domain.repository

import com.naam.stockresearch.data.model.CandleDto
import com.naam.stockresearch.domain.model.MarketInstrument
import com.naam.stockresearch.domain.model.ScanSignal

interface MarketRepository {
    suspend fun login(email: String, password: String): Result<Unit>
    suspend fun loadInstruments(exchange: String? = null): Result<List<MarketInstrument>>
    suspend fun loadCandles(symbol: String, timeframe: String = "1D"): Result<List<CandleDto>>
    suspend fun getMarketRegime(): Result<Map<String, Any>>
    suspend fun runScan(profileId: String? = null): Result<List<ScanSignal>>
    suspend fun runAiResearch(symbol: String, prompt: String): Result<Map<String, Any>>
    suspend fun getTechnicals(symbol: String): Result<Map<String, Any>>
    suspend fun getPatterns(symbol: String): Result<Map<String, Any>>
    suspend fun getNews(symbol: String? = null): Result<Map<String, Any>>
    suspend fun getFundamentals(symbol: String): Result<Map<String, Any>>
    suspend fun evaluateRisk(symbol: String, entry: Double, stop: Double, target: Double): Result<Map<String, Any>>
    suspend fun computeGreeks(spot: Double, strike: Double, optionType: String): Result<Map<String, Any>>
    suspend fun getPortfolioSnapshot(): Result<Map<String, Any>>
    suspend fun runBacktest(symbol: String): Result<Map<String, Any>>
    suspend fun getBacktestHistory(): Result<List<Map<String, Any>>>
    suspend fun getPaperAccount(): Result<Map<String, Any>>
    suspend fun placePaperOrder(symbol: String, side: String, qty: Int, price: Double): Result<Map<String, Any>>
    suspend fun getJournal(): Result<Map<String, Any>>
    suspend fun addJournalEntry(symbol: String, entry: Double, exit: Double?, qty: Int): Result<Map<String, Any>>
    suspend fun getWatchlists(): Result<List<Map<String, Any>>>
    suspend fun createWatchlist(name: String, symbols: List<String>): Result<Map<String, Any>>
    suspend fun getAlerts(): Result<List<Map<String, Any>>>
    suspend fun createAlert(symbol: String, threshold: Double): Result<Map<String, Any>>
}
