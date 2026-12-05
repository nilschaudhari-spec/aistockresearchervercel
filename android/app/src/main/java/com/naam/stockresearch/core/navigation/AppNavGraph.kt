package com.naam.stockresearch.core.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.naam.stockresearch.features.ai.AiResearchScreen
import com.naam.stockresearch.features.alerts.AlertsScreen
import com.naam.stockresearch.features.backtesting.BacktestingSummaryScreen
import com.naam.stockresearch.features.charts.InteractiveChartScreen
import com.naam.stockresearch.features.dashboard.DashboardScreen
import com.naam.stockresearch.features.derivatives.DerivativesScreen
import com.naam.stockresearch.features.fundamentals.FundamentalsScreen
import com.naam.stockresearch.features.journal.TradeJournalScreen
import com.naam.stockresearch.features.market.MarketOverviewScreen
import com.naam.stockresearch.features.news.NewsScreen
import com.naam.stockresearch.features.papertrading.PaperTradingScreen
import com.naam.stockresearch.features.patterns.PatternsScreen
import com.naam.stockresearch.features.portfolio.PortfolioScreen
import com.naam.stockresearch.features.research.StockResearchScreen
import com.naam.stockresearch.features.risk.RiskScreen
import com.naam.stockresearch.features.scanner.ScannerScreen
import com.naam.stockresearch.features.settings.SettingsScreen
import com.naam.stockresearch.features.watchlists.WatchlistsScreen

@Composable
fun AppNavGraph() {
    val navController = rememberNavController()
    NavHost(navController = navController, startDestination = "dashboard") {
        composable("dashboard") { DashboardScreen(onNavigate = { navController.navigate(it) }) }
        composable("market") { MarketOverviewScreen() }
        composable("scanner") { ScannerScreen() }
        composable("research") { StockResearchScreen() }
        composable("charts") { InteractiveChartScreen() }
        composable("patterns") { PatternsScreen() }
        composable("news") { NewsScreen() }
        composable("fundamentals") { FundamentalsScreen() }
        composable("derivatives") { DerivativesScreen() }
        composable("portfolio") { PortfolioScreen() }
        composable("risk") { RiskScreen() }
        composable("backtesting") { BacktestingSummaryScreen() }
        composable("papertrading") { PaperTradingScreen() }
        composable("journal") { TradeJournalScreen() }
        composable("watchlists") { WatchlistsScreen() }
        composable("alerts") { AlertsScreen() }
        composable("ai") { AiResearchScreen() }
        composable("settings") { SettingsScreen() }
    }
}
