package com.naam.stockresearch.core.preferences

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

private val Context.dataStore by preferencesDataStore(name = "stock_research_prefs")

@Singleton
class TokenPreferences @Inject constructor(
    @ApplicationContext private val context: Context
) {
    private val accessTokenKey = stringPreferencesKey("access_token")
    private val refreshTokenKey = stringPreferencesKey("refresh_token")
    private val defaultExchangeKey = stringPreferencesKey("default_exchange")

    val accessTokenFlow: Flow<String?> = context.dataStore.data.map { it[accessTokenKey] }
    val defaultExchangeFlow: Flow<String> = context.dataStore.data.map { it[defaultExchangeKey] ?: "NSE" }

    suspend fun saveTokens(accessToken: String, refreshToken: String) {
        context.dataStore.edit { prefs ->
            prefs[accessTokenKey] = accessToken
            prefs[refreshTokenKey] = refreshToken
        }
    }

    suspend fun saveDefaultExchange(exchange: String) {
        context.dataStore.edit { prefs ->
            prefs[defaultExchangeKey] = exchange
        }
    }

    suspend fun clear() {
        context.dataStore.edit { it.clear() }
    }
}
