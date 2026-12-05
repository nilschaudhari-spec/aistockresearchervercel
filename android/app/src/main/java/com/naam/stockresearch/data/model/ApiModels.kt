package com.naam.stockresearch.data.model

import com.google.gson.annotations.SerializedName

data class LoginRequest(val email: String, val password: String)

data class TokenResponse(
    @SerializedName("access_token") val accessToken: String,
    @SerializedName("refresh_token") val refreshToken: String,
    @SerializedName("expires_in_minutes") val expiresInMinutes: Int
)

data class InstrumentDto(
    val id: String,
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    val exchange: String,
    val symbol: String,
    val name: String,
    @SerializedName("instrument_type") val instrumentType: String,
    val sector: String
)

data class CandleDto(
    val timestamp: String,
    val open: Double,
    val high: Double,
    val low: Double,
    val close: Double,
    val volume: Double
)

data class HistoricalCandlesDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    val timeframe: String,
    val count: Int,
    val candles: List<CandleDto>
)

data class ScannerRunRequestDto(
    @SerializedName("profile_id") val profileId: String? = null,
    val page: Int = 1,
    @SerializedName("page_size") val pageSize: Int = 20
)

data class ScannerItemDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    val exchange: String,
    val price: Double,
    @SerializedName("change_pct") val changePct: Double,
    val trend: String,
    val pattern: String,
    @SerializedName("research_score") val researchScore: Double,
    @SerializedName("risk_score") val riskScore: Double,
    val trigger: String
)

data class ScannerResponseDto(
    val total: Int,
    val results: List<ScannerItemDto>
)

data class ResearchRunRequestDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    @SerializedName("request_text") val requestText: String,
    val timeframe: String = "1D"
)

data class ResearchRunResponseDto(
    @SerializedName("report_id") val reportId: String?,
    @SerializedName("workflow_id") val workflowId: String,
    val status: String,
    val report: Map<String, Any>
)

data class PaperOrderRequestDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    val side: String,
    val quantity: Int,
    val price: Double
)

data class TradeRiskRequestDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    @SerializedName("entry_price") val entryPrice: Double,
    @SerializedName("stop_loss") val stopLoss: Double,
    @SerializedName("target_price") val targetPrice: Double
)

data class BacktestRequestDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    val timeframe: String = "1D",
    @SerializedName("initial_capital") val initialCapital: Double = 1000000.0
)

data class OptionGreeksRequestDto(
    val spot: Double,
    val strike: Double,
    @SerializedName("days_to_expiry") val daysToExpiry: Int = 14,
    val iv: Double = 0.16,
    @SerializedName("option_type") val optionType: String = "CE"
)

data class WatchlistCreateDto(
    val name: String,
    val symbols: List<String>
)

data class AlertCreateDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    @SerializedName("alert_type") val alertType: String = "price_above",
    val threshold: Double
)

data class JournalEntryCreateDto(
    @SerializedName("canonical_symbol") val canonicalSymbol: String,
    val side: String = "BUY",
    @SerializedName("entry_price") val entryPrice: Double,
    @SerializedName("exit_price") val exitPrice: Double?,
    val quantity: Int,
    @SerializedName("setup_tag") val setupTag: String = "breakout",
    @SerializedName("emotion_tag") val emotionTag: String = "disciplined"
)
