# ThemeDemo · NiceNCM 第三方主题示例

这是一个可直接运行的最小第三方主题模板，展示如何仅依赖 **NiceNCM 公开稳定 SDK（v1.0 契约）** 注册并渲染一套完整主题界面，无需触碰任何下划线私有属性。

## 包含的示例能力

- **版本兼容声明**：在 `manifest.json` 中通过 `min_nicencm_version` 声明最低 NiceNCM 版本要求；
- **主题注册与自动清理**：通过 `plugin.themes.register(...)` 注册主题，插件卸载时框架会自动注销；
- **声明式主题设置**：通过 `fields` 声明外观与强调色，自动生成「控制中心 → 主题界面 → 主题设置」配置项并通过 `theme.settings` 实时订阅；
- **公开稳定音乐 SDK**：
  - `music.player` / `music.library`：播放控制与曲库加载；
  - `sdk.presentation`：封面、艺人名与时长格式化；
  - `sdk.listening.open(owner)`：读取本机听歌统计（只读）；
  - `sdk.recentTracks.list(owner)`：统计本机最近播放的曲目数，点击「刷新统计」重新读取。

## 如何安装试用

> 已发布的 v0.15.3 可以显示主题卡片，但无法切换到第三方主题。请使用包含[主题切换修复](https://github.com/Asumiv/NiceNCM/commit/dfbbfa93491e0d151ff4ba0da18938a2b5c7c5b3)的版本，或按[主仓库说明](https://github.com/Asumiv/NiceNCM#从源码构建)构建。

1. 使用 NiceNCM v0.15.0 或更高版本，按[安装指南](../README.md)取得 `ThemeDemo.zip`；
2. 在网易云音乐中按 `Ctrl + Shift + P` 打开「控制中心 → 插件管理」，将 `ThemeDemo.zip` 拖入导入区或点击「选择插件包…」一键导入；
3. 切到「控制中心 → 主题界面」，点击新增的 **Minimal Studio** 卡片即可切换体验。
