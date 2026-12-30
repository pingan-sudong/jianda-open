package com.sudong.jianda;

import android.content.ContentUris;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.widget.Toast;

import androidx.core.content.FileProvider;

import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;

/**
 * 文件导出插件：JS 生成内容(base64) → 分块写入「公共下载目录」→ 用系统应用打开。
 * Android 10+ 用 MediaStore.Downloads（无需存储权限，公共可见）；低版本用公共 Download 目录。
 * 文件真正落在系统「下载」，退出 App 后在任意文件管理器都能找到并打开。
 * 调用：begin({name}) → write({chunk})×N → finish({name,mime})；open({name,mime}) 再次打开。
 */
@CapacitorPlugin(name = "FileExporter")
public class FileExporterPlugin extends Plugin {

    private OutputStream pendingOut;  // 当前写入流
    private Uri pendingUri;           // Android 10+ MediaStore Uri
    private File pendingFile;         // 低版本公共目录文件

    private boolean useMediaStore() { return Build.VERSION.SDK_INT >= 29; }

    private String mimeOf(String name) {
        String n = (name == null ? "" : name).toLowerCase();
        if (n.endsWith(".pdf")) return "application/pdf";
        if (n.endsWith(".md")) return "text/markdown";
        return "application/octet-stream";
    }

    @PluginMethod
    public void begin(PluginCall call) {
        String name = call.getString("name");
        if (name == null || name.trim().isEmpty()) { call.reject("Must provide a file name"); return; }
        try {
            Context ctx = getContext();
            String mime = mimeOf(name);
            if (useMediaStore()) {
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.Downloads.DISPLAY_NAME, name);
                cv.put(MediaStore.Downloads.MIME_TYPE, mime);
                cv.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                cv.put(MediaStore.Downloads.IS_PENDING, 1);
                pendingUri = ctx.getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                if (pendingUri == null) { call.reject("无法创建下载文件"); return; }
                pendingOut = ctx.getContentResolver().openOutputStream(pendingUri);
                pendingFile = null;
            } else {
                File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
                if (dir != null && !dir.exists()) dir.mkdirs();
                pendingFile = new File(dir, name);
                pendingOut = new FileOutputStream(pendingFile, false);
                pendingUri = null;
            }
            if (pendingOut == null) { call.reject("无法打开文件流"); return; }
            JSObject ret = new JSObject();
            ret.put("ok", true);
            ret.put("path", useMediaStore() ? String.valueOf(pendingUri) : pendingFile.getAbsolutePath());
            call.resolve(ret);
        } catch (Exception e) {
            call.reject(e.getMessage() == null ? "begin failed" : e.getMessage());
        }
    }

    @PluginMethod
    public void write(PluginCall call) {
        String chunk = call.getString("chunk");
        if (pendingOut == null) { call.reject("No pending file; call begin first"); return; }
        if (chunk == null) { call.reject("Missing chunk"); return; }
        try {
            byte[] bytes = Base64.decode(chunk, Base64.DEFAULT);
            pendingOut.write(bytes);
            pendingOut.flush();
            JSObject ret = new JSObject();
            ret.put("ok", true);
            ret.put("written", bytes.length);
            call.resolve(ret);
        } catch (Exception e) {
            call.reject(e.getMessage() == null ? "write failed" : e.getMessage());
        }
    }

    @PluginMethod
    public void finish(PluginCall call) {
        String mime = call.getString("mime");
        if (mime == null || mime.isEmpty()) mime = (pendingFile != null) ? mimeOf(pendingFile.getName()) : "application/octet-stream";
        if (pendingOut == null) { call.reject("No pending file; call begin first"); return; }
        Uri uri = pendingUri;
        File f = pendingFile;
        try {
            pendingOut.close();
            pendingOut = null;
            if (useMediaStore() && uri != null) {
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.Downloads.IS_PENDING, 0);
                getContext().getContentResolver().update(uri, cv, null, null);
            }
        } catch (Exception ignored) {}
        pendingUri = null;
        pendingFile = null;
        JSObject ret = new JSObject();
        ret.put("ok", true);
        ret.put("path", uri != null ? uri.toString() : (f != null ? f.getAbsolutePath() : ""));
        call.resolve(ret);
        Uri openUri = uri != null ? uri
                : (f != null ? FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f) : null);
        if (openUri != null) openUri(openUri, mime);
    }

    @PluginMethod
    public void list(PluginCall call) {
        try {
            JSArray arr = new JSArray();
            if (useMediaStore()) {
                String[] proj = {MediaStore.Downloads._ID, MediaStore.Downloads.DISPLAY_NAME,
                        MediaStore.Downloads.SIZE, MediaStore.Downloads.DATE_MODIFIED, MediaStore.Downloads.MIME_TYPE};
                Cursor c = getContext().getContentResolver().query(MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                        proj, null, null, MediaStore.Downloads.DATE_MODIFIED + " DESC");
                if (c != null) {
                    while (c.moveToNext()) {
                        String n = c.getString(c.getColumnIndexOrThrow(MediaStore.Downloads.DISPLAY_NAME));
                        String m = c.getString(c.getColumnIndexOrThrow(MediaStore.Downloads.MIME_TYPE));
                        if (n == null) continue;
                        String low = n.toLowerCase();
                        if (!(low.endsWith(".pdf") || low.endsWith(".md"))) continue;
                        JSObject o = new JSObject();
                        o.put("name", n);
                        o.put("size", c.getLong(c.getColumnIndexOrThrow(MediaStore.Downloads.SIZE)));
                        o.put("mtime", c.getLong(c.getColumnIndexOrThrow(MediaStore.Downloads.DATE_MODIFIED)));
                        o.put("mime", m != null ? m : mimeOf(n));
                        arr.put(o);
                    }
                    c.close();
                }
            } else {
                File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
                if (dir != null && dir.isDirectory()) {
                    File[] fs = dir.listFiles();
                    if (fs != null) {
                        java.util.Arrays.sort(fs, new java.util.Comparator<File>() {
                            public int compare(File a, File b) { return Long.compare(b.lastModified(), a.lastModified()); }
                        });
                        for (File file : fs) {
                            String n = file.getName().toLowerCase();
                            if (!(n.endsWith(".pdf") || n.endsWith(".md"))) continue;
                            JSObject o = new JSObject();
                            o.put("name", file.getName());
                            o.put("size", file.length());
                            o.put("mtime", file.lastModified());
                            o.put("mime", mimeOf(file.getName()));
                            arr.put(o);
                        }
                    }
                }
            }
            JSObject ret = new JSObject();
            ret.put("ok", true);
            ret.put("files", arr);
            call.resolve(ret);
        } catch (Exception e) {
            call.reject(e.getMessage() == null ? "list failed" : e.getMessage());
        }
    }

    @PluginMethod
    public void open(PluginCall call) {
        String name = call.getString("name");
        String mime = call.getString("mime");
        if (mime == null || mime.isEmpty()) mime = mimeOf(name);
        try {
            Uri uri = null;
            if (useMediaStore()) {
                String[] proj = {MediaStore.Downloads._ID, MediaStore.Downloads.MIME_TYPE};
                String sel = MediaStore.Downloads.DISPLAY_NAME + "=?";
                Cursor c = getContext().getContentResolver().query(MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                        proj, sel, new String[]{name}, MediaStore.Downloads.DATE_MODIFIED + " DESC");
                if (c != null && c.moveToNext()) {
                    long id = c.getLong(c.getColumnIndexOrThrow(MediaStore.Downloads._ID));
                    uri = ContentUris.withAppendedId(MediaStore.Downloads.EXTERNAL_CONTENT_URI, id);
                    String m = c.getString(c.getColumnIndexOrThrow(MediaStore.Downloads.MIME_TYPE));
                    if (m != null && !m.isEmpty()) mime = m;
                    c.close();
                }
            } else {
                File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
                File f = new File(dir, name);
                if (f.exists()) uri = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f);
            }
            if (uri == null) { call.reject("File not found"); return; }
            openUri(uri, mime);
            JSObject ret = new JSObject();
            ret.put("ok", true);
            call.resolve(ret);
        } catch (Exception e) {
            call.reject(e.getMessage() == null ? "open failed" : e.getMessage());
        }
    }

    private void openUri(final Uri uri, final String mime) {
        try {
            final Context ctx = getContext();
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, mime);
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            getBridge().execute(new Runnable() {
                public void run() {
                    try {
                        ctx.startActivity(intent);
                    } catch (Exception e) {
                        try { Toast.makeText(ctx, "无法打开文件：" + e.getMessage(), Toast.LENGTH_LONG).show(); }
                        catch (Exception ignored) {}
                    }
                }
            });
        } catch (Exception ignored) {}
    }
}
