package com.naam.stockresearch.core.database

import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase

@Entity(tableName = "cached_instruments")
data class CachedInstrumentEntity(
    @PrimaryKey val canonicalSymbol: String,
    val exchange: String,
    val symbol: String,
    val name: String,
    val instrumentType: String,
    val sector: String
)

@Dao
interface InstrumentDao {
    @Query("SELECT * FROM cached_instruments ORDER BY canonicalSymbol ASC")
    suspend fun getAll(): List<CachedInstrumentEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(items: List<CachedInstrumentEntity>)
}

@Database(entities = [CachedInstrumentEntity::class], version = 1, exportSchema = false)
abstract class AppDatabase : RoomDatabase() {
    abstract fun instrumentDao(): InstrumentDao
}
