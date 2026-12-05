package com.naam.stockresearch.utils

import java.text.NumberFormat
import java.util.Locale

object Formatters {
    fun formatInr(amount: Double): String {
        val fmt = NumberFormat.getCurrencyInstance(Locale("en", "IN"))
        return fmt.format(amount)
    }

    fun formatPct(pct: Double): String {
        val sign = if (pct > 0) "+" else ""
        return "$sign${String.format(Locale.US, "%.2f", pct)}%"
    }
}
