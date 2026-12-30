package com.sudong.jianda;

import android.content.Intent;
import android.net.Uri;

import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/**
 * 用 Android 系统最可靠的机制打开外部 URL（APK 下载地址）。
 * 官方 Capacitor 文档推荐：Intent.ACTION_VIEW + startActivity（无需结果）。
 * 不依赖 Chrome Custom Tabs，交给系统浏览器/默认应用接手，立即 resolve，
 * 避免 Browser 插件在 Custom Tabs 绑定失败时 Promise 永远 pending。
 * JS 侧通过 Capacitor.nativePromise('UrlOpener', 'open', { url }) 直接调原生，
 * 无需加载任何插件 JS 模块。
 */
@CapacitorPlugin(name = "UrlOpener")
public class UrlOpenerPlugin extends Plugin {

    @PluginMethod
    public void open(PluginCall call) {
        String url = call.getString("url");
        if (url == null || url.trim().isEmpty()) {
            call.reject("Must provide a URL to open");
            return;
        }
        try {
            Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getActivity().startActivity(intent);
            call.resolve();
        } catch (Exception ex) {
            String msg = ex.getLocalizedMessage();
            call.reject(msg == null ? "open failed" : msg);
        }
    }
}
