package com.sudong.jianda;

import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.widget.Toast;

import androidx.core.content.FileProvider;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;

/**
 * 按 Android 官方 DownloadManager 指引实现的 APK 自更新插件。
 *
 * 官方做法：
 *  1) getSystemService(DOWNLOAD_SERVICE) 拿 DownloadManager
 *  2) DownloadManager.Request 设 URI/目标位置/MIME，enqueue() 后台下载（失败自动重试）
 *  3) 监听 ACTION_DOWNLOAD_COMPLETE；同时轮询 COLUMN_BYTES_DOWNLOADED_SO_FAR / COLUMN_TOTAL_SIZE_BYTES 计算进度
 *  4) 通过 bridge.eval() 把进度回传给页面 window.__apkProgress(pct, status)，显示实时进度条
 *  5) 下载完成后 FileProvider content Uri + ACTION_VIEW 弹出系统安装界面
 *
 * JS 侧：Capacitor.nativePromise('ApkUpdater', 'download', { url }) 直接调原生，
 * 无需加载任何插件 JS 模块。
 */
@CapacitorPlugin(name = "ApkUpdater")
public class ApkUpdaterPlugin extends Plugin {

    private static final String APK_NAME = "jianda-update.apk";
    private long downloadId = -1;
    private boolean polling = false;

    @Override
    public void load() {
        // 动态注册下载完成广播
        try {
            BroadcastReceiver receiver = new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    long id = intent.getLongExtra(DownloadManager.EXTRA_DOWNLOAD_ID, -1L);
                    if (downloadId != -1L && id == downloadId) {
                        progress(100, "installing");
                        installDownloadedApk(id);
                    }
                }
            };
            IntentFilter filter = new IntentFilter(DownloadManager.ACTION_DOWNLOAD_COMPLETE);
            getContext().registerReceiver(receiver, filter);
        } catch (Exception ignored) {
        }
    }

    /** 把下载进度回传给网页（在 UI 线程执行 JS） */
    private void progress(final int pct, final String status) {
        String js = "javascript:try{window.__apkProgress(" + pct + ",'" + status + "')}catch(e){}";
        try {
            getBridge().eval(js, null);
        } catch (Exception ignored) {
        }
    }

    @PluginMethod
    public void download(PluginCall call) {
        String url = call.getString("url");
        if (url == null || url.trim().isEmpty()) {
            call.reject("Must provide a URL to download");
            return;
        }
        try {
            Context ctx = getContext();

            // 删除旧包，避免同名导致 DownloadManager 直接判定完成
            File dest = new File(
                    Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                    APK_NAME);
            if (dest.exists()) {
                //noinspection ResultOfMethodCallIgnored
                dest.delete();
            }

            DownloadManager dm = (DownloadManager) ctx.getSystemService(Context.DOWNLOAD_SERVICE);
            if (dm == null) {
                call.reject("DownloadManager unavailable");
                return;
            }

            DownloadManager.Request req = new DownloadManager.Request(Uri.parse(url));
            req.setTitle("检答网精选荟萃 新版本");
            req.setDescription("正在下载安装包…");
            req.setMimeType("application/vnd.android.package-archive");
            req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            req.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, APK_NAME);
            try {
                req.allowScanningByMediaScanner();
            } catch (Exception ignored) {
            }

            downloadId = dm.enqueue(req);
            progress(0, "downloading");
            startPolling(dm, downloadId);

            JSObject ret = new JSObject();
            ret.put("id", downloadId);
            ret.put("status", "enqueued");
            call.resolve(ret);
        } catch (Exception e) {
            String msg = e.getLocalizedMessage();
            call.reject(msg == null ? "download failed" : msg);
        }
    }

    /** 轮询下载进度并回传页面（DownloadManager 本身无实时进度回调，官方方式是查询） */
    private void startPolling(final DownloadManager dm, final long id) {
        if (polling) return;
        polling = true;
        new Thread(new Runnable() {
            @Override
            public void run() {
                for (int i = 0; i < 600; i++) { // 最多 10 分钟
                    try {
                        Thread.sleep(500);
                        DownloadManager.Query q = new DownloadManager.Query();
                        q.setFilterById(id);
                        Cursor c = dm.query(q);
                        if (c == null) continue;
                        try {
                            if (c.moveToFirst()) {
                                int statusIdx = c.getColumnIndex(DownloadManager.COLUMN_STATUS);
                                int bytesIdx = c.getColumnIndex(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR);
                                int totalIdx = c.getColumnIndex(DownloadManager.COLUMN_TOTAL_SIZE_BYTES);
                                int status = statusIdx >= 0 ? c.getInt(statusIdx) : -1;
                                long bytes = bytesIdx >= 0 ? c.getLong(bytesIdx) : 0L;
                                long total = totalIdx >= 0 ? c.getLong(totalIdx) : -1L;

                                if (status == DownloadManager.STATUS_RUNNING
                                        || status == DownloadManager.STATUS_PENDING) {
                                    int pct = 0;
                                    if (total > 0) {
                                        pct = (int) (bytes * 100L / total);
                                        if (pct > 99) pct = 99; // 留 100 给完成态
                                    }
                                    progress(pct, "downloading");
                                } else if (status == DownloadManager.STATUS_SUCCESSFUL) {
                                    progress(100, "installing");
                                    installDownloadedApk(id);
                                    polling = false;
                                    return;
                                } else if (status == DownloadManager.STATUS_FAILED) {
                                    progress(0, "failed");
                                    polling = false;
                                    return;
                                }
                            }
                        } finally {
                            c.close();
                        }
                    } catch (Exception e) {
                        polling = false;
                        return;
                    }
                }
                polling = false;
            }
        }).start();
    }

    private void installDownloadedApk(long id) {
        try {
            final Context ctx = getContext();
            DownloadManager dm = (DownloadManager) ctx.getSystemService(Context.DOWNLOAD_SERVICE);

            Uri apkUri = null;
            if (dm != null) {
                try {
                    apkUri = dm.getUriForDownloadedFile(id);
                } catch (Exception ignored) {
                }
            }
            if (apkUri == null) {
                File dest = new File(
                        Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                        APK_NAME);
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                    apkUri = FileProvider.getUriForFile(ctx, ctx.getPackageName() + ".fileprovider", dest);
                } else {
                    apkUri = Uri.fromFile(dest);
                }
            }

            final Intent install = new Intent(Intent.ACTION_VIEW);
            install.setDataAndType(apkUri, "application/vnd.android.package-archive");
            install.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            install.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);

            getBridge().execute(new Runnable() {
                @Override
                public void run() {
                    try {
                        ctx.startActivity(install);
                    } catch (Exception e) {
                        try {
                            Toast.makeText(ctx, "无法打开安装界面：" + e.getMessage(), Toast.LENGTH_LONG).show();
                        } catch (Exception ignored) {
                        }
                    }
                }
            });
        } catch (Exception ignored) {
        }
    }
}
