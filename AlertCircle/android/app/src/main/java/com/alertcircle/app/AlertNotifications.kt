package com.alertcircle.app

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.os.Build

object AlertNotifications {
    const val CHANNEL_ID = "alertcircle_emergency"
    fun createChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            val channel = NotificationChannel(CHANNEL_ID, "Emergency alerts", NotificationManager.IMPORTANCE_HIGH)
            channel.description = "High-priority alerts from trusted contacts"
            channel.enableVibration(true)
            manager.createNotificationChannel(channel)
        }
    }
}
