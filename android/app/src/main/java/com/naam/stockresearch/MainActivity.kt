package com.naam.stockresearch

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.material3.Surface
import com.naam.stockresearch.core.navigation.AppNavGraph
import com.naam.stockresearch.core.ui.StockResearchTheme
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            StockResearchTheme {
                Surface {
                    AppNavGraph()
                }
            }
        }
    }
}
