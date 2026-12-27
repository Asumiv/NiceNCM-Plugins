# 上架与更新

第三方插件请按下方流程提交市场条目。修改[官方示例](examples/)或 [SDK 中文手册](examples/SDK.md) 可直接向本仓库提交 PR。只改文档时，无需重新打包或修改索引。向本仓库提交的内容均按 [MIT 许可证](LICENSE) 发布；第三方插件本体归各自作者所有，遵循其源仓库许可证。

## 第三方插件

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

1. 修改 `examples/<slug>/` 中的代码，更新清单版本。在仓库根目录运行 `node --test examples/test.mjs` 和 `.\examples\pack.ps1`。
2. 按[主仓库的验证步骤](https://github.com/Asumiv/NiceNCM/blob/main/docs/verification.md#官方插件示例)检查 ZIP 与源码是否一致，并测试导入和卸载。将源码及对应的 ZIP 一起合入 `main`。
3. 再提交 `plugins/<slug>.json`。保留 `repository` 为 `Asumiv/NiceNCM-Plugins`，在 `release.tag` 填入包含安装包的完整 40 位提交 SHA，`release.asset` 填写 `<slug>.zip`。同步版本、字节数、SHA256 和更新说明。

校验器从指定提交的 `examples/packages/` 下载 ZIP。市场始终使用索引指定的版本，示例页的手动下载链接则指向 `main` 上的安装包。
