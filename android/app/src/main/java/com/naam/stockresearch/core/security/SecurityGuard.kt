package com.naam.stockresearch.core.security

object SecurityGuard {
    const val LIVE_TRADING_ENABLED = false
    const val PAPER_TRADING_ENABLED = true

    fun sanitizeSymbol(input: String): String =
        input.trim().uppercase().replace(Regex("[^A-Z0-9:_-]"), "")
}
