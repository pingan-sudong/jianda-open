# 检答网精选荟萃（开源仓库）

> 最高人民检察院官网「检答网集萃」公开内容的**非官方学习汇编**。
> 应用名：检答网精选荟萃 · 包名 `com.sudong.jianda` · 许可证 MIT（代码部分）

## 这是什么

- 一个纯前端离线 App（Android / 网页），收录 **150 条**最高检官网「检答网集萃」公开答疑，
  每条均保存**官方原文链接**，可逐条回溯。
- **无自有服务器、无中转**：App 每天两次（08:00 / 20:00 附近随机时刻）直连官网增量采集，
  仅在**确有新增答疑**时于右上角铃铛消息中心提示（不弹横幅、不发假通知）。
- 支持阅读页字号调节（13–24px）、浅色/护眼/夜间三种阅读主题、单条与批量 **PDF / Markdown 导出**，
  导出的文档均包含官方原文链接。

## 目录结构

```
web/            网页版源码（单文件内核 index.html + data.js + version.json + vendor 字体/jsPDF）
android/        Capacitor 6.1.2 原生工程（Gradle 8.2.1 / SDK 34 / minSdk 22）
icon/           应用图标（纯检察藏蓝底 + 白色「检答 / 精选」两行）
tools/          构建、采集、字体补丁、端到端测试脚本
```

## 网页版部署

`web/` 目录即完整站点，任意静态托管即可（Gitee Pages 为主地址，GitHub Pages 为备地址）。

- 首页：`https://<你的域名>/index.html`
- 更新清单：`web/version.json`（App 内检查更新读取此文件）

## 重新构建网页内核

```bash
cd tools
python3 build_jianda.py        # 读取 fada_src 骨架 + official_150.json → 生成 web/index.html
python3 patch_fonts.py         # 补齐「荟萃」二字字形（四套字体，标题不混用黑体）
```

## 重新采集官方数据

```bash
cd tools
python3 collect_150.py         # 按官方公开目录抓取，输出 official_150.json（含原文链接）
```

## 打包 Android

```bash
cd android
# 首次：npm install @capacitor/cli@6 @capacitor/android@6
npx cap sync android
./gradlew assembleRelease
```

签名信息**不在本仓库**，存放于私有仓库 `jianda-private`（密钥库 + 已签名 APK）。

## 在线地址

- 网页版（当前对外可用）：https://pingan-sudong.github.io/jianda-web/
- 源码镜像：https://gitee.com/sudong22/jianda-open ｜ https://github.com/pingan-sudong/jianda-open
- 安装包（各版本）：https://github.com/pingan-sudong/jianda-open/releases

> Gitee 未实名认证时 raw 与 Release 附件匿名下载返回 403，故网页与安装包当前由 GitHub 提供；
> 完成实名认证并开启 Gitee Pages 后可切回 Gitee。

## 数据来源与合规声明

- 数据全部来自最高人民检察院官网「检答网集萃」公开栏目（`www.spp.gov.cn`、`news.jcrb.com`、`newspaper.jcrb.com`）。
- 本项目为个人学习汇编，与最高人民检察院及中国检察报社**无隶属、无授权关系**，
  版权归原作者所有；如权利人不便，请通过仓库 Issue 联系下架对应条目。
