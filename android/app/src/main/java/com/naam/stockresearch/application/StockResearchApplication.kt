package com.naam.stockresearch.application

import android.app.Application
import com.naam.stockresearch.core.notifications.AlertNotificationHelper
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class StockResearchApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        AlertNotificationHelper.ensureChannel(this)
    }
}
