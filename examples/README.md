# NiceNCM 官方插件示例

在 Windows 版 [NiceNCM](https://github.com/Asumiv/NiceNCM) 中运行的四个独立示例。推荐从「正在听」开始。打开插件设置就能看见结果，无需编译客户端。

[插件市场](../README.md) · [中文 SDK 手册](SDK.md) · [下载 NiceNCM](https://github.com/Asumiv/NiceNCM/releases/latest) · [反馈问题](https://github.com/Asumiv/NiceNCM-Plugins/issues)

| 示例与源码 | 可以学到什么 | 额外权限 | 安装包 |
| --- | --- | --- | --- |
| [正在听](TrackPanel/main.js) | 显示当前曲目、订阅切歌、记住显示选项、清理订阅 | 无 | [TrackPanel.zip](https://github.com/Asumiv/NiceNCM-Plugins/raw/refs/heads/main/examples/packages/TrackPanel.zip) |
| [歌曲速查](SongSearch/main.js) | 手动搜索、加载下一页、处理空结果和请求乱序 | 无，搜索会联网 | [SongSearch.zip](https://github.com/Asumiv/NiceNCM-Plugins/raw/refs/heads/main/examples/packages/SongSearch.zip) |
| [插件自检](ApiDemo/main.js) | 文件读写、目录监听、原生接口、跨插件调用 | 手动授权 fs、native | [ApiDemo.zip](https://github.com/Asumiv/NiceNCM-Plugins/raw/refs/heads/main/examples/packages/ApiDemo.zip) |
| [Minimal Studio](ThemeDemo/main.js) | 注册主题、设置配色、播放喜欢的音乐、查看本月统计 | 无，曲库需要登录 | [ThemeDemo.zip](https://github.com/Asumiv/NiceNCM-Plugins/raw/refs/heads/main/examples/packages/ThemeDemo.zip) |

## 安装第一个插件

1. 安装 NiceNCM v0.15.0 或更高版本。以下示例按 v0.15.3 的 SDK 17 编写，公开契约版本为 `1.0`。
2. 下载上表中的 **TrackPanel.zip**。每个 ZIP 对应一个插件。仓库首页的 Download ZIP 含多份清单，无法直接导入。
3. 在网易云音乐中按 `Ctrl + Shift + P`，打开「插件管理」，将 ZIP 拖入导入区，或点击「选择插件包…」。
4. 切换到 Spotify 或 Apple Music，播放一首歌。打开「插件管理 → 正在听 → 插件设置」，切歌时歌名会更新。取消「显示歌手」后重新打开，选项应保持不变。

插件与页面共享执行环境，只导入你信任的代码。文件和原生权限仅约束相应 SDK 调用。自检示例会在自己的数据目录写入并清理测试文件。

## 复制一份，改成自己的插件

1. 将 [TrackPanel](TrackPanel/) 复制到 `cloudmusic.exe` 所在目录下的 `NiceNCM/Plugins/MyFirstPlugin/`。确保目录里直接包含 `manifest.json` 和 `main.js`。
2. 用 UTF-8 保存文件。将清单的 `slug` 改为 `MyFirstPlugin`，并为 `name` 设置新名称。修改 `main.js` 中的歌名显示逻辑。
3. 在插件管理中点击「重新扫描」，打开新插件的设置验证结果。开发时可以勾选「自动重载变更」。同一标识只保留一个目录或压缩包。
4. 打包自己的插件时，把清单和入口脚本直接放在 ZIP 根目录。要重新生成本仓库的示例包，请在 `NiceNCM-Plugins` 根目录打开 PowerShell，运行以下命令。

```powershell
node --test examples/test.mjs
.\examples\pack.ps1
```

测试使用 Node.js 内置测试工具和模拟的宿主对象，打包使用 Windows PowerShell 或 PowerShell 7。两者都无需安装 npm 依赖。打包脚本读取 `examples/` 下带清单的子目录，输出到 `examples/packages/`，只收录清单及声明的同层入口脚本。

## 下一步

- [发布自己的插件](../CONTRIBUTING.md) · [维护官方示例](../CONTRIBUTING.md#维护官方示例)
- [正在听的练习](TrackPanel/README.md) · [歌曲速查的分页示例](SongSearch/README.md)
- [插件自检的权限说明](ApiDemo/README.md) · [第三方主题的安装方法](ThemeDemo/README.md)
- [NiceNCM 宿主开发指南](https://github.com/Asumiv/NiceNCM/blob/main/docs/development.md) · [主项目插件指南](https://github.com/Asumiv/NiceNCM/blob/main/plugins/README.md)

本目录中的示例遵循仓库根目录的 [MIT 许可证](../LICENSE)。
