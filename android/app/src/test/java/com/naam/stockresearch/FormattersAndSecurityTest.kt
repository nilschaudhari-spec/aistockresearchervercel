package com.naam.stockresearch

import com.naam.stockresearch.core.security.SecurityGuard
import com.naam.stockresearch.data.model.CandleDto
import com.naam.stockresearch.domain.usecase.RunScannerUseCase
import com.naam.stockresearch.utils.Formatters
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class FormattersAndSecurityTest {
    @Test
    fun liveTradingRemainsDisabledByDefault() {
        assertFalse(SecurityGuard.LIVE_TRADING_ENABLED)
        assertTrue(SecurityGuard.PAPER_TRADING_ENABLED)
    }

    @Test
    fun symbolSanitizationAndPercentFormattingWork() {
        assertEquals("NSE:RELIANCE", SecurityGuard.sanitizeSymbol(" nse:reliance! "))
        assertEquals("+2.50%", Formatters.formatPct(2.5))
        assertEquals("-1.25%", Formatters.formatPct(-1.25))
    }

    @Test
    fun candleDtoAndInrFormatterVerifyCorrectly() = runTest {
        val bar = CandleDto("2026-11-28T09:15:00Z", 100.0, 105.0, 99.0, 104.0, 10000.0)
        assertTrue(bar.high >= bar.close)
        assertTrue(Formatters.formatInr(1250.0).contains("1,250"))
    }
}
