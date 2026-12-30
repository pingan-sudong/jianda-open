package com.sudong.jianda;

import android.os.Bundle;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // 必须在 super.onCreate() 之前注册：bridge 在 super.onCreate 内部创建。
        // ApkUpdater：官方 DownloadManager 下载 + 完成后弹安装界面（主方案）
        // UrlOpener：ACTION_VIEW 直接打开链接（兜底）
        registerPlugin(ApkUpdaterPlugin.class);
        registerPlugin(UrlOpenerPlugin.class);
        registerPlugin(FileExporterPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
