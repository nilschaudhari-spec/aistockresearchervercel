package com.naam.stockresearch.domain.usecase

import com.naam.stockresearch.domain.model.ScanSignal
import com.naam.stockresearch.domain.repository.MarketRepository
import javax.inject.Inject

class RunScannerUseCase @Inject constructor(
    private val repository: MarketRepository
) {
    suspend operator fun invoke(profileId: String? = null): Result<List<ScanSignal>> =
        repository.runScan(profileId)
}
