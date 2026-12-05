package com.naam.stockresearch.core.notifications

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.os.Build

object AlertNotificationHelper {
    const val CHANNEL_ID = "stock_research_alerts"

    fun ensureChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as? NotificationManager
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Market & Risk Alerts",
                NotificationManager.IMPORTANCE_DEFAULT
            ).apply {
                description = "Alerts from NSE, BSE, and MCX scanners and risk limits"
            }
            manager?.createNotificationChannel(channel)
        }
    }
}
