# 上架与更新

1. 按 [SDK 文档](examples/SDK.md) 开发插件，在客户端验证安装、加载、卸载和重启。
2. 将 manifest.json 和全部入口 JS 放在压缩包根目录，使用 ZIP 格式，后缀 .plugin 或 .zip。只接受清单与入口 JS，最多 256 个文件，压缩后不超过 8 MiB、解压后不超过 16 MiB。不要附加二进制、链接或加密文件。
3. 将安装包上传到自己的公开 GitHub Release。可用 PowerShell 的 Get-FileHash 和 Get-Item 获取 SHA256 和字节数。
4. 在 plugins/ 中添加与 slug 同名的 JSON，提交 PR。由维护者核对作者、源码与发布包。请勿手改 index.json。
5. 更新时保留 slug 和仓库归属，递增版本、替换 release 字段及更新说明。说明新增权限的用途。

```json
{
  "slug": "MyPlugin",
  "name": "我的插件",
  "version": "1.0.0",
  "description": "显示当前曲目。",
  "author": "example",
  "repository": "example/MyPlugin",
  "category": "playback",
  "tags": ["曲目"],
  "min_nicencm_version": "0.16.0",
  "permissions": [],
  "release": {
    "tag": "v1.0.0",
    "asset": "MyPlugin.plugin",
    "size": 1234,
    "sha256": "替换为实际的 64 位小写十六进制摘要"
  },
  "changelog": "首次发布。"
}
```

- 名称、描述、slug、三段式版本、最低宿主版本、权限及其顺序必须与清单一致。未声明最低版本填 null，未声明权限填 []。权限仅支持 fs 和 native。
- 分类可选 theme、lyrics、playback、tools、other。标签最多 8 个。slug、版本标签与文件名请使用英文字母、数字、点、下划线、短横线，以字母或数字开头。
- 本地预检需要 Python 3.10+ 和 Node.js 20+。运行 `python scripts/catalog.py` 后仅提交自己的插件 JSON。校验规则以 [catalog.py](scripts/catalog.py) 为准。

## 维护官方示例

在仓库根目录运行 `node --test examples/test.mjs` 和 `.\examples\pack.ps1`。先提交并推送示例源码与对应的 ZIP，再更新 `plugins/` 中的条目。官方示例的 `repository` 固定为 `Asumiv/NiceNCM-Plugins`，`release.tag` 填写包含安装包的完整 40 位提交 SHA，`release.asset` 为 `<slug>.zip`。校验器从该提交的 `examples/packages/` 下载并核对安装包。
