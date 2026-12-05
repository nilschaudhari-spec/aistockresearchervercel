package com.naam.stockresearch.domain.model

data class MarketInstrument(
    val canonicalSymbol: String,
    val exchange: String,
    val symbol: String,
    val name: String,
    val instrumentType: String,
    val sector: String
)

data class ScanSignal(
    val canonicalSymbol: String,
    val exchange: String,
    val price: Double,
    val changePct: Double,
    val trend: String,
    val pattern: String,
    val researchScore: Double,
    val riskScore: Double,
    val trigger: String
)
