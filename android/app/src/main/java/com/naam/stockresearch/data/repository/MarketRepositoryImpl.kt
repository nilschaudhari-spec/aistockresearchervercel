package com.naam.stockresearch.data.repository

import com.naam.stockresearch.core.database.CachedInstrumentEntity
import com.naam.stockresearch.core.preferences.TokenPreferences
import com.naam.stockresearch.data.api.StockResearchApi
import com.naam.stockresearch.data.datasource.LocalInstrumentDataSource
import com.naam.stockresearch.data.model.AlertCreateDto
import com.naam.stockresearch.data.model.BacktestRequestDto
import com.naam.stockresearch.data.model.CandleDto
import com.naam.stockresearch.data.model.JournalEntryCreateDto
import com.naam.stockresearch.data.model.LoginRequest
import com.naam.stockresearch.data.model.OptionGreeksRequestDto
import com.naam.stockresearch.data.model.PaperOrderRequestDto
import com.naam.stockresearch.data.model.ResearchRunRequestDto
import com.naam.stockresearch.data.model.ScannerRunRequestDto
import com.naam.stockresearch.data.model.TradeRiskRequestDto
import com.naam.stockresearch.data.model.WatchlistCreateDto
import com.naam.stockresearch.domain.model.MarketInstrument
import com.naam.stockresearch.domain.model.ScanSignal
import com.naam.stockresearch.domain.repository.MarketRepository
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class MarketRepositoryImpl @Inject constructor(
    private val api: StockResearchApi,
    private val localDataSource: LocalInstrumentDataSource,
    private val tokenPreferences: TokenPreferences
) : MarketRepository {

    override suspend fun login(email: String, password: String): Result<Unit> = runCatching {
        val tokens = api.login(LoginRequest(email, password))
        tokenPreferences.saveTokens(tokens.accessToken, tokens.refreshToken)
    }

    override suspend fun loadInstruments(exchange: String?): Result<List<MarketInstrument>> = runCatching {
        try {
            val remote = api.getInstruments(exchange)
            localDataSource.saveAll(
                remote.map {
                    CachedInstrumentEntity(
                        canonicalSymbol = it.canonicalSymbol,
                        exchange = it.exchange,
                        symbol = it.symbol,
                        name = it.name,
                        instrumentType = it.instrumentType,
                        sector = it.sector
                    )
                }
            )
            remote.map {
                MarketInstrument(it.canonicalSymbol, it.exchange, it.symbol, it.name, it.instrumentType, it.sector)
            }
        } catch (e: Exception) {
            val cached = localDataSource.getCached()
            if (cached.isNotEmpty()) {
                cached.map {
                    MarketInstrument(it.canonicalSymbol, it.exchange, it.symbol, it.name, it.instrumentType, it.sector)
                }
            } else {
                throw e
            }
        }
    }

    override suspend fun loadCandles(symbol: String, timeframe: String): Result<List<CandleDto>> = runCatching {
        api.getCandles(symbol, timeframe).candles
    }

    override suspend fun getMarketRegime(): Result<Map<String, Any>> = runCatching {
        api.getMarketRegime()
    }

    override suspend fun runScan(profileId: String?): Result<List<ScanSignal>> = runCatching {
        val res = api.runScanner(ScannerRunRequestDto(profileId = profileId))
        res.results.map {
            ScanSignal(
                canonicalSymbol = it.canonicalSymbol,
                exchange = it.exchange,
                price = it.price,
                changePct = it.changePct,
                trend = it.trend,
                pattern = it.pattern,
                researchScore = it.researchScore,
                riskScore = it.riskScore,
                trigger = it.trigger
            )
        }
    }

    override suspend fun runAiResearch(symbol: String, prompt: String): Result<Map<String, Any>> = runCatching {
        api.runResearch(ResearchRunRequestDto(symbol, prompt)).report
    }

    override suspend fun getTechnicals(symbol: String): Result<Map<String, Any>> = runCatching {
        api.getTechnicals(symbol)
    }

    override suspend fun getPatterns(symbol: String): Result<Map<String, Any>> = runCatching {
        api.getPatterns(symbol)
    }

    override suspend fun getNews(symbol: String?): Result<Map<String, Any>> = runCatching {
        api.getNews(symbol)
    }

    override suspend fun getFundamentals(symbol: String): Result<Map<String, Any>> = runCatching {
        api.getFundamentals(symbol)
    }

    override suspend fun evaluateRisk(symbol: String, entry: Double, stop: Double, target: Double): Result<Map<String, Any>> = runCatching {
        api.evaluateTradeRisk(TradeRiskRequestDto(symbol, entry, stop, target))
    }

    override suspend fun computeGreeks(spot: Double, strike: Double, optionType: String): Result<Map<String, Any>> = runCatching {
        api.computeGreeks(OptionGreeksRequestDto(spot = spot, strike = strike, optionType = optionType))
    }

    override suspend fun getPortfolioSnapshot(): Result<Map<String, Any>> = runCatching {
        val list = api.getPortfolios()
        val firstId = list.firstOrNull()?.get("id")?.toString()
            ?: return@runCatching mapOf("message" to "No portfolios created yet")
        api.getPortfolioAnalysis(firstId)
    }

    override suspend fun runBacktest(symbol: String): Result<Map<String, Any>> = runCatching {
        api.runBacktest(BacktestRequestDto(symbol))
    }

    override suspend fun getBacktestHistory(): Result<List<Map<String, Any>>> = runCatching {
        api.getBacktestHistory()
    }

    override suspend fun getPaperAccount(): Result<Map<String, Any>> = runCatching {
        api.getPaperAccount()
    }

    override suspend fun placePaperOrder(symbol: String, side: String, qty: Int, price: Double): Result<Map<String, Any>> = runCatching {
        api.submitPaperOrder(PaperOrderRequestDto(symbol, side, qty, price))
    }

    override suspend fun getJournal(): Result<Map<String, Any>> = runCatching {
        api.getJournal()
    }

    override suspend fun addJournalEntry(symbol: String, entry: Double, exit: Double?, qty: Int): Result<Map<String, Any>> = runCatching {
        api.addJournalEntry(JournalEntryCreateDto(symbol, "BUY", entry, exit, qty))
    }

    override suspend fun getWatchlists(): Result<List<Map<String, Any>>> = runCatching {
        api.getWatchlists()
    }

    override suspend fun createWatchlist(name: String, symbols: List<String>): Result<Map<String, Any>> = runCatching {
        api.createWatchlist(WatchlistCreateDto(name, symbols))
    }

    override suspend fun getAlerts(): Result<List<Map<String, Any>>> = runCatching {
        api.getAlerts()
    }

    override suspend fun createAlert(symbol: String, threshold: Double): Result<Map<String, Any>> = runCatching {
        api.createAlert(AlertCreateDto(symbol, "price_above", threshold))
    }
}
