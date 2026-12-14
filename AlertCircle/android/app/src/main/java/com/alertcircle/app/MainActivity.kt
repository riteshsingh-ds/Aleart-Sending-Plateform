package com.alertcircle.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import okhttp3.OkHttpClient
import okhttp3.Request
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        AlertNotifications.createChannel(this)
        setContent {
            MaterialTheme {
                Surface(Modifier.fillMaxSize(), color = Color(0xFF0B1220)) {
                    Column(Modifier.fillMaxSize().padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center) {
                        Text("AlertCircle", color = Color.White, style = MaterialTheme.typography.headlineLarge)
                        Text("One alert. Every trusted connection.", color = Color.LightGray)
                        Spacer(Modifier.height(24.dp))
                        Text("Connect this Android client to your deployed API.", color = Color.White)
                        Text("Configure Firebase and authenticated API flows before real-world use.",
                            color = Color.LightGray)
                    }
                }
            }
        }
    }
}
