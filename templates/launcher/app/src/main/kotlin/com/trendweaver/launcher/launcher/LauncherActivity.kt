package com.trendweaver.launcher.launcher

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.ApplicationInfo
import android.content.pm.LauncherApps
import android.content.pm.PackageManager
import android.graphics.drawable.Drawable
import android.os.Bundle
import android.view.KeyEvent
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.GridView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.getSystemService
import androidx.recyclerview.widget.GridLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.trendweaver.launcher.R
import com.trendweaver.launcher.api.TrendWeaverApiClient
import com.trendweaver.launcher.api.TrendDto
import kotlinx.coroutines.*
import timber.log.Timber

/**
 * Custom launcher with trending app suggestions and doppelgänger app pairings
 */
class LauncherActivity : AppCompatActivity() {

    private lateinit var appGridView: RecyclerView
    private lateinit var scope: CoroutineScope
    private val appList = mutableListOf<AppInfo>()
    private var trends = listOf<TrendDto>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_launcher)

        scope = CoroutineScope(Dispatchers.Main + Job())

        appGridView = findViewById(R.id.app_grid)
        appGridView.layoutManager = GridLayoutManager(this, 4)
        appGridView.adapter = AppGridAdapter(appList)

        loadInstalledApps()
        registerPackageChangeReceiver()
        fetchTrendingApps()

        Timber.d("Launcher activity created")
    }

    private fun loadInstalledApps() {
        scope.launch(Dispatchers.Default) {
            val pm = packageManager
            val apps = mutableListOf<AppInfo>()

            val packages = pm.getInstalledApplications(PackageManager.GET_META_DATA)
            packages
                .filter {
                    (it.flags and ApplicationInfo.FLAG_SYSTEM) == 0 || (it.flags and ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
                }
                .forEach { appInfo ->
                    try {
                        val label = pm.getApplicationLabel(appInfo).toString()
                        val icon = pm.getApplicationIcon(appInfo)
                        apps.add(
                            AppInfo(
                                packageName = appInfo.packageName,
                                label = label,
                                icon = icon
                            )
                        )
                    } catch (e: Exception) {
                        Timber.e(e, "Failed to load app: ${appInfo.packageName}")
                    }
                }

            withContext(Dispatchers.Main) {
                appList.clear()
                appList.addAll(apps.sortedBy { it.label })
                appGridView.adapter?.notifyDataSetChanged()
                Timber.d("Loaded ${appList.size} apps")
            }
        }
    }

    private fun fetchTrendingApps() {
        scope.launch {
            try {
                val apiService = TrendWeaverApiClient.create(this@LauncherActivity)
                trends = apiService.getLatestTrends(limit = 10)
                Timber.d("Fetched ${trends.size} trending apps")
                // Could use trends to highlight/suggest apps
            } catch (e: Exception) {
                Timber.e(e, "Failed to fetch trending apps")
            }
        }
    }

    private fun registerPackageChangeReceiver() {
        val receiver = PackageChangeReceiver { loadInstalledApps() }
        val filter = IntentFilter().apply {
            addAction(Intent.ACTION_PACKAGE_ADDED)
            addAction(Intent.ACTION_PACKAGE_REMOVED)
            addDataScheme("package")
        }
        registerReceiver(receiver, filter, Context.RECEIVER_EXPORTED)
    }

    override fun onKeyDown(keyCode: Int, event: KeyEvent?): Boolean {
        return when (keyCode) {
            KeyEvent.KEYCODE_HOME -> true
            else -> super.onKeyDown(keyCode, event)
        }
    }

    override fun onKeyUp(keyCode: Int, event: KeyEvent?): Boolean {
        return when (keyCode) {
            KeyEvent.KEYCODE_HOME -> true
            else -> super.onKeyUp(keyCode, event)
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        scope.cancel()
    }

    private inner class AppGridAdapter(private val apps: List<AppInfo>) :
        RecyclerView.Adapter<AppViewHolder>() {

        override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): AppViewHolder {
            val view = LayoutInflater.from(parent.context)
                .inflate(R.layout.item_app_icon, parent, false)
            return AppViewHolder(view)
        }

        override fun onBindViewHolder(holder: AppViewHolder, position: Int) {
            val app = apps[position]

            // Check if this app is part of a doppelgänger pair
            val trend = trends.firstOrNull { it.title.contains(app.label, ignoreCase = true) }
            val isDoppelganger = trend?.isDoppelganger ?: false

            holder.bind(app, isDoppelganger)

            holder.itemView.setOnClickListener {
                launchApp(app.packageName)
            }
        }

        override fun getItemCount() = apps.size
    }

    private fun launchApp(packageName: String) {
        try {
            val intent = packageManager.getLaunchIntentForPackage(packageName)
            if (intent != null) {
                startActivity(intent)
            }
        } catch (e: Exception) {
            Timber.e(e, "Failed to launch app: $packageName")
        }
    }
}

/**
 * App information data class
 */
data class AppInfo(
    val packageName: String,
    val label: String,
    val icon: Drawable
)

/**
 * ViewHolder for app icons
 */
class AppViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
    private val iconView = itemView.findViewById<android.widget.ImageView>(R.id.app_icon)
    private val labelView = itemView.findViewById<android.widget.TextView>(R.id.app_label)
    private val doppelgangerBadge = itemView.findViewById<View>(R.id.doppelganger_badge)

    fun bind(app: AppInfo, isDoppelganger: Boolean) {
        iconView.setImageDrawable(app.icon)
        labelView.text = app.label
        doppelgangerBadge.visibility = if (isDoppelganger) View.VISIBLE else View.GONE
    }
}

/**
 * Broadcast receiver for package changes
 */
class PackageChangeReceiver(private val onPackageChanged: () -> Unit) : BroadcastReceiver() {
    override fun onReceive(context: Context?, intent: Intent?) {
        when (intent?.action) {
            Intent.ACTION_PACKAGE_ADDED,
            Intent.ACTION_PACKAGE_REMOVED,
            Intent.ACTION_PACKAGE_CHANGED -> {
                onPackageChanged()
                Timber.d("Package changed: ${intent.data}")
            }
        }
    }
}
