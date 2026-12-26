# NiceNCM 插件市场

[打开 NiceNCM](https://github.com/Asumiv/NiceNCM) → Ctrl + Shift + P → 插件市场。在这里可以搜索、安装和手动更新插件。权限和设置在「插件管理」中调整。

- [上架指南](CONTRIBUTING.md) · [插件列表](plugins/) · [客户端索引](index.json) · [官方示例与安装包](examples/) · [SDK 文档](examples/SDK.md)
- 第三方插件由开发者在 GitHub Releases 分发。官方示例的源码、安装包和 [AGPL-3.0-only 许可证](examples/LICENSE) 位于本仓库的 `examples/` 目录。
- 插件与客户端页面共享执行环境。请检查来源和代码。SHA256 一致只表示下载内容与收录包一致。
- 发现问题请提交 Issue，附上插件名、版本与复现方法。请勿提交账号信息、Cookie 或令牌。

## 开发插件

从 [正在听](examples/TrackPanel/main.js) 学习订阅播放状态，用 [歌曲速查](examples/SongSearch/main.js) 练习搜索和分页。[插件自检](examples/ApiDemo/) 演示权限和原生接口，[Minimal Studio](examples/ThemeDemo/) 演示主题注册与卸载。

在仓库根目录运行 `node --test examples/test.mjs` 验证示例。打包和导入步骤见 [示例指南](examples/README.md)。

## 维护流程

审核每条 PR 的仓库归属、作者授权、实际安装包源代码、声明权限和网络行为。禁止冒用其他作者或通过变更脚本绕过校验。合并后 Actions 自动发布索引。新增或变更包会重新下载校验，手动运行 Plugin catalog 可以全量复检。

紧急撤回时将问题包的 SHA256（小写）追加到 revoked.json，保留对应插件条目以保留 slug 归属。客户端刷新后会阻止该包的新安装及更新，并提示用户自行停用已安装的问题版本。
