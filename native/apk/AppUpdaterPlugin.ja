package com.draftduel.web;

import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;

import androidx.core.content.FileProvider;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;

/**
 * Downloads the latest release APK and opens the Android package installer.
 * Used by the update banner inside index.html.
 */
@CapacitorPlugin(name = "AppUpdater")
public class AppUpdaterPlugin extends Plugin {

    private static final String APK_NAME = "DraftDuel-update.apk";

    @PluginMethod
    public void install(PluginCall call) {
        final String url = call.getString("url");
        if (url == null || url.isEmpty()) {
            call.reject("missing_url");
            return;
        }

        final Context ctx = getContext();

        // Android 8+ requires the user to allow installs from this app once.
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                && !ctx.getPackageManager().canRequestPackageInstalls()) {
            try {
                Intent settings = new Intent(
                        Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + ctx.getPackageName()));
                settings.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                ctx.startActivity(settings);
            } catch (Exception ignored) {
            }
            call.reject("allow_install");
            return;
        }

        final File apk = new File(
                ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), APK_NAME);
        if (apk.exists()) {
            //noinspection ResultOfMethodCallIgnored
            apk.delete();
        }

        final DownloadManager dm =
                (DownloadManager) ctx.getSystemService(Context.DOWNLOAD_SERVICE);
        if (dm == null) {
            call.reject("no_download_manager");
            return;
        }

        try {
            DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
            req.setTitle("Draft Duel update");
            req.setDescription("Downloading the latest version...");
            req.setMimeType("application/vnd.android.package-archive");
            req.setNotificationVisibility(
                    DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            req.setDestinationInExternalFilesDir(
                    ctx, Environment.DIRECTORY_DOWNLOADS, APK_NAME);

            final long id = dm.enqueue(req);
            call.resolve();

            final Handler handler = new Handler(Looper.getMainLooper());
            final Runnable[] poll = new Runnable[1];
            poll[0] = new Runnable() {
                int tries = 0;

                @Override
                public void run() {
                    tries++;
                    Cursor cursor = null;
                    try {
                        DownloadManager.Query query =
                                new DownloadManager.Query().setFilterById(id);
                        cursor = dm.query(query);
                        if (cursor != null && cursor.moveToFirst()) {
                            int status = cursor.getInt(cursor.getColumnIndexOrThrow(
                                    DownloadManager.COLUMN_STATUS));
                            if (status == DownloadManager.STATUS_SUCCESSFUL) {
                                openInstaller(apk);
                                return;
                            }
                            if (status == DownloadManager.STATUS_FAILED) {
                                notifyListeners("updateFailed", new JSObject());
                                return;
                            }
                        }
                    } catch (Exception ignored) {
                    } finally {
                        if (cursor != null) {
                            try {
                                cursor.close();
                            } catch (Exception ignored) {
                            }
                        }
                    }
                    if (tries < 600) {
                        handler.postDelayed(this, 700);
                    }
                }
            };
            handler.postDelayed(poll[0], 700);
        } catch (Exception e) {
            try {
                call.reject("download_failed");
            } catch (Exception ignored) {
            }
        }
    }

    private void openInstaller(File apk) {
        try {
            Context ctx = getContext();
            Uri uri = FileProvider.getUriForFile(
                    ctx, ctx.getPackageName() + ".fileprovider", apk);
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, "application/vnd.android.package-archive");
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            ctx.startActivity(intent);
            JSObject result = new JSObject();
            result.put("installing", true);
            notifyListeners("updateReady", result);
        } catch (Exception e) {
            JSObject err = new JSObject();
            err.put("message", String.valueOf(e.getMessage()));
            notifyListeners("updateFailed", err);
        }
    }
}
