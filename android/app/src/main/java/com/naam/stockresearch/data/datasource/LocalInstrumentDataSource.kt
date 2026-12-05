package com.naam.stockresearch.data.datasource

import com.naam.stockresearch.core.database.CachedInstrumentEntity
import com.naam.stockresearch.core.database.InstrumentDao
import javax.inject.Inject

class LocalInstrumentDataSource @Inject constructor(
    private val dao: InstrumentDao
) {
    suspend fun getCached(): List<CachedInstrumentEntity> = dao.getAll()
    suspend fun saveAll(items: List<CachedInstrumentEntity>) = dao.upsertAll(items)
}
