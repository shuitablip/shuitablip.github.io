下载指南 | GitHub 上有两个 DMG，哪个适合你的 Mac？打开「关于本机」，看一行就能选。 | 2026-12-28

# Mac 下载 Clash Verge Rev，该选 aarch64 还是 x64？

下载了一个 ZIP，解压后看到一堆文件夹，找不到能拖进「应用程序」的 App？先看一眼自己点的是哪个按钮。如果是仓库首页的 **Code → Download ZIP**，你拿到的是项目源码。

装 Mac 版，直接打开 [Clash Verge Rev 官方发布页](https://github.com/clash-verge-rev/clash-verge-rev/releases/latest)，找到「下载地址」下的 **macOS**。页面上有两个选项，先别两个都下。

## 1. 在 Mac 上看一行

点屏幕左上角的苹果菜单，选 **关于本机**。不用猜电脑是哪一年买的，只看下面这行。

| 关于本机显示什么 | 发布页点哪项 | 下载文件名的末尾 |
|---|---|---|
| 芯片　Apple M 系列，例如 Apple M2 | Apple M芯片 | `_aarch64.dmg` |
| 处理器　Intel，例如 Intel Core i5 | Intel芯片 | `_x64.dmg` |

<img src="./clash-verge-mac-download.png" width="100%" alt="从苹果菜单打开关于本机，Apple M 系列选 Apple M芯片，对应 _aarch64.dmg；Intel 选 Intel芯片，对应 _x64.dmg。">

## 2. 已经下载了？先看文件名末尾

假设「关于本机」写的是 **Apple M2**。打开访达的「下载」文件夹，你可能看到这两个名字。这里用官方 v2.6.0 举例。

- `Clash.Verge_2.6.0_aarch64.dmg` 对上了。即使文件名里没写 M2，也不用再找一个叫「M2 版」的包。
- `Clash.Verge_2.6.0_x64.dmg` 对应 Intel。这时回到发布页，点「Apple M芯片」。

如果只看见文件名，没看见扩展名，选中文件后按 **Command + I**，展开「名称与扩展名」查看。找到对应的 DMG 后，双击打开；如果窗口里有应用图标和「应用程序」文件夹，把前者拖到后者。

## 3. 装好能打开，为什么还没有节点？

能打开客户端，先别重装。**同一个安装包不会因为多下几次就出现你的节点。** 已经有订阅的，先到客户端的「订阅」页，看看自己的配置有没有导入并启用。需要别人帮忙看截图时，遮住完整订阅地址和二维码。

如果节点已经列出来，网页却打不开，接着看 [导入成功却无法连接的 5 步排查](https://shuitablip.github.io/clash-verge-connection-troubleshooting.html)。

### 🌳 [树懒云](https://lanlan.shulangyun.com/?aff=GitHub#/register?code=HA2iAOlR)

还没选订阅的，可以从上面的邀请入口了解树懒云。选之前先算一笔账。假设你平时每天用 2 GB，这个月还要下载一个 20 GB 的模型，按 30 天算就是 **2 × 30 + 20 = 80 GB**。把这笔用量和套餐里的流量、计费倍率对一对，再决定买哪档。

## 核对资料

- [Apple 支持 · 从「关于本机」辨认 Mac 芯片](https://support.apple.com/zh-cn/116943)
- [GitHub 文档 · 下载源码和发行版文件](https://docs.github.com/zh/repositories/working-with-files/using-files/downloading-files-from-github)
- [Clash Verge Rev · 本文示例版本 v2.6.0](https://github.com/clash-verge-rev/clash-verge-rev/releases/tag/v2.6.0)

下一步：[Clash Verge Rev 装好了，为什么一个节点都没有？](https://shuitablip.github.io/clash-verge-no-nodes.html)
