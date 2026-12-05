package com.naam.stockresearch.data.api

import com.naam.stockresearch.data.model.AlertCreateDto
import com.naam.stockresearch.data.model.BacktestRequestDto
import com.naam.stockresearch.data.model.HistoricalCandlesDto
import com.naam.stockresearch.data.model.InstrumentDto
import com.naam.stockresearch.data.model.JournalEntryCreateDto
import com.naam.stockresearch.data.model.LoginRequest
import com.naam.stockresearch.data.model.OptionGreeksRequestDto
import com.naam.stockresearch.data.model.PaperOrderRequestDto
import com.naam.stockresearch.data.model.ResearchRunRequestDto
import com.naam.stockresearch.data.model.ResearchRunResponseDto
import com.naam.stockresearch.data.model.ScannerResponseDto
import com.naam.stockresearch.data.model.ScannerRunRequestDto
import com.naam.stockresearch.data.model.TokenResponse
import com.naam.stockresearch.data.model.TradeRiskRequestDto
import com.naam.stockresearch.data.model.WatchlistCreateDto
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

interface StockResearchApi {
    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): TokenResponse

    @GET("instruments")
    suspend fun getInstruments(@Query("exchange") exchange: String? = null): List<InstrumentDto>

    @GET("market-data/candles/{symbol}")
    suspend fun getCandles(
        @Path("symbol") symbol: String,
        @Query("timeframe") timeframe: String = "1D"
    ): HistoricalCandlesDto

    @GET("market-data/regime")
    suspend fun getMarketRegime(): Map<String, Any>

    @POST("scanner/run")
    suspend fun runScanner(@Body request: ScannerRunRequestDto): ScannerResponseDto

    @POST("research/run")
    suspend fun runResearch(@Body request: ResearchRunRequestDto): ResearchRunResponseDto

    @GET("technical-analysis/{symbol}")
    suspend fun getTechnicals(@Path("symbol") symbol: String): Map<String, Any>

    @GET("patterns/{symbol}")
    suspend fun getPatterns(@Path("symbol") symbol: String): Map<String, Any>

    @GET("news")
    suspend fun getNews(@Query("symbol") symbol: String? = null): Map<String, Any>

    @GET("fundamentals/{symbol}")
    suspend fun getFundamentals(@Path("symbol") symbol: String): Map<String, Any>

    @POST("risk/evaluate-trade")
    suspend fun evaluateTradeRisk(@Body request: TradeRiskRequestDto): Map<String, Any>

    @POST("risk/derivatives/greeks")
    suspend fun computeGreeks(@Body request: OptionGreeksRequestDto): Map<String, Any>

    @GET("portfolio")
    suspend fun getPortfolios(): List<Map<String, Any>>

    @GET("portfolio/{id}/analysis")
    suspend fun getPortfolioAnalysis(@Path("id") portfolioId: String): Map<String, Any>

    @POST("backtesting/run")
    suspend fun runBacktest(@Body request: BacktestRequestDto): Map<String, Any>

    @GET("backtesting/history")
    suspend fun getBacktestHistory(): List<Map<String, Any>>

    @GET("paper-trading/account")
    suspend fun getPaperAccount(): Map<String, Any>

    @POST("paper-trading/orders")
    suspend fun submitPaperOrder(@Body order: PaperOrderRequestDto): Map<String, Any>

    @GET("trade-journal")
    suspend fun getJournal(): Map<String, Any>

    @POST("trade-journal")
    suspend fun addJournalEntry(@Body entry: JournalEntryCreateDto): Map<String, Any>

    @GET("watchlists")
    suspend fun getWatchlists(): List<Map<String, Any>>

    @POST("watchlists")
    suspend fun createWatchlist(@Body body: WatchlistCreateDto): Map<String, Any>

    @GET("alerts")
    suspend fun getAlerts(): List<Map<String, Any>>

    @POST("alerts")
    suspend fun createAlert(@Body body: AlertCreateDto): Map<String, Any>
}
