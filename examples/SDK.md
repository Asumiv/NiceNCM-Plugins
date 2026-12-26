# NiceNCM 插件 SDK 中文手册

[示例与安装](README.md) · [生命周期](#生命周期) · [搜索与分页](#搜索与分页) · [播放器](#播放器) · [歌词](#歌词) · [歌单和账号](#歌单和账号) · [本机统计](#本机统计) · [主题](#主题) · [权限](#权限) · [排错](#排错)

本文依据 [NiceNCM v0.15.3](https://github.com/Asumiv/NiceNCM/tree/v0.15.3) 的插件加载器和音乐接口编写。示例在客户端内运行。除完整入口外，下文的函数片段放在插件的 `main.js` 中，变量 `sdk` 指 `plugin.sdk`。标为异步的方法需要等待 Promise，并在调用处处理失败。

## 从两个文件开始

在安装目录的 `NiceNCM/Plugins/HelloMusic/` 中放入以下文件，打开插件管理重新扫描。无需 Node.js、npm 或打包 DLL。

**manifest.json**

```json
{
  "manifest_version": 1,
  "slug": "HelloMusic",
  "name": "音乐小窗示例",
  "version": "1.0.0",
  "min_nicencm_version": "0.15.0",
  "injects": { "Main": [{ "file": "main.js" }] }
}
```

**main.js**

```js
plugin.onLoad(({ manifest, sdk }) => {
  console.log(manifest.name, sdk.apiContractVersion);
});

plugin.onConfig(({ ui, sdk }) => {
  const song = ui.music?.player.getState().song;
  const text = song ? song.name + ' · ' + sdk.presentation.artists(song)
                    : '切换到主题界面并播放一首歌，再打开此面板';
  return dom('p', { textContent: text });
});
```

打开「插件设置」即可看到当前曲目。这里读取的是打开面板时的快照。要随切歌更新，参见 [TrackPanel](TrackPanel/main.js)。

| 字段 | 类型与用途 |
| --- | --- |
| `manifest_version` | 数字 1，表示插件清单格式 |
| `slug` | 唯一标识，缺省取目录名。首位为英文字母或数字，其后允许字母、数字、点、下划线和短横线。影响启用状态、配置与权限，更新时保持不变 |
| `name`、`version`、`description` | 名称与插件版本是非空字符串，描述可选 |
| `min_nicencm_version` | 可选的宿主最低版本，写成 `0.15.0`，不要加 v。旧宿主可能尚未实现此检查 |
| `permissions` | 可选数组，成员只能是 `"fs"`、`"native"`。只申请用到的权限 |
| `injects.Main` | 非空入口数组，按顺序执行。每项的 `file` 与清单同层且大小写一致。脚本作用域独立，共享同一个 plugin 对象 |

`plugin.app.getVersion()` 返回 NiceNCM 核心插件版本。音乐 SDK 的 `sdk.version` 为数字 **17**，用于主题注册。公开接口契约 `sdk.apiContractVersion` 为字符串 **"1.0"**。这三个版本用途不同。

## 生命周期

| 调用 | 触发时机与返回值 |
| --- | --- |
| `plugin.onLoad(fn)` | 入口脚本执行时同步注册至少一个。宿主依次调用并等待返回的 Promise，参数是插件对象 |
| `plugin.onAllPluginsLoaded(fn)` | 本轮加载后访问其他插件的导出。目标可能没安装、未启用或加载失败 |
| `plugin.onConfig(fn)` | 每次展开设置时调用，返回一个 HTMLElement 或解析为该元素的 Promise。收起时面板元素被移除 |
| `plugin.onUnload(fn)` | 热替换、重试、卸载等清理时，按注册的反序执行并等待。关闭页面时不能依赖异步清理完成 |
| `plugin.getConfig(key, fallback)` | 从本机按 slug 和键名读取 JSON。缺失或读取失败时返回 fallback |
| `plugin.setConfig(key, value)` | 同步写入可 JSON 序列化的值，成功返回 true，写入失败可能抛错。账号切换不会自动切换配置 |

入口是普通严格模式脚本。可直接使用 `plugin`、`dom`、`loadedPlugins`、`betterncm`，不支持顶层 import。优先使用公开插件接口，避免下划线开头的宿主内部属性。

- 在按钮点击等操作里调用 `await sdk.whenReady()` 等待客户端通道。默认超时 5000 毫秒。不要在 onLoad 内等待整个框架的 start 或 ready，这会形成循环等待。
- `dom(tag, props, ...children)` 等价于 `plugin.utils.dom`。class 可传字符串或数组，style 可传对象。歌名、评论等外部内容通过 textContent 展示。
- `plugin.utils.delay(ms)` 返回 Promise。`waitForFunction(fn, interval, timeout)` 等待首个真值，`waitForElement(selector, interval, timeout)` 等待元素，默认每 100 毫秒检查一次、10 秒超时返回 null。
- 通过 `plugin.mainPlugin` 导出功能，其他插件通过 `loadedPlugins[slug]` 读取。每次操作时重新查找，避免热重载后继续使用旧实例。

```js
plugin.onLoad(() => {
  plugin.mainPlugin.currentTitle = () =>
    plugin.ui.music?.player.getState().song?.name || '';
});
// 另一个插件中可用 loadedPlugins.HelloMusic?.currentTitle?.()
```

## 搜索与分页

在线 ID 使用正整数或十进制正整数字符串。推荐保留字符串，避免长 ID 转数字后丢失精度。关键词去掉首尾空白后长度为 1 到 200。offset 从 0 开始。不同列表的下一页参数不同。

| 读取方法 | 返回结果与翻页方式 |
| --- | --- |
| `sdk.songs.search(keyword, { limit, offset, needCorrect })` | 异步返回 `{ items, total, more, queryRewrite }`。limit 默认 30，范围 1 到 100。needCorrect 默认 true。下一页累加本次 items.length，空页或 more 为 false 时停止 |
| `sdk.artists.search`、`sdk.albums.search`、`sdk.playlists.search` | 参数为关键词和 `{limit, offset}`，返回 `{items, total, more, nextOffset}`。将 nextOffset 用作下一次 offset |
| `sdk.playlists.getTracks(id, options)` | 返回歌曲数组。limit 默认 500，最大 1000。部分 ID 可能没有详情，完整歌单优先用 syncTracks |
| `sdk.playlists.searchTracks(id, keyword, options)` | 返回 `{items, more, nextOffset}`。limit 默认 50，最大 500，下一页使用 nextOffset |
| `sdk.cloud.list({limit, offset})` | limit 默认 100，范围 1 到 100。返回 `{items, total, nextOffset, more, meta}`，meta 含 used 和 capacity |
| `sdk.comments.getLatest(id, options)` | 返回 `{items, total, next}`。下一页把非空 next 整体传为 options，不能拿歌曲搜索的 offset 代替 |

```js
async function searchPage(keyword, offset = 0) {
  const { sdk } = plugin;
  await sdk.whenReady();
  const { items, more } = await sdk.songs.search(keyword, { limit: 10, offset });
  return { items, next: more && items.length ? offset + items.length : null };
}
```

[SongSearch](SongSearch/main.js) 展示了如何防止上一次请求覆盖新的搜索结果。若用户更换账号或关闭插件，也应让旧请求的回调失效。

### 曲目与资料库

- `sdk.songs.get(id)` 返回一首歌或 null。`getMany(ids)` 接收 1 到 1000 个 ID，返回可用歌曲数组。按 ID 匹配结果，避免依赖下标。`hotSearches()` 返回最多 8 个热搜词。
- `sdk.artists.get(id)` 返回歌手资料 meta 和热门歌曲 items。`getSongs(id, options)` 与 `getAlbums(id, options)` 返回带 nextOffset 的分页结果。`getSimilar(id)` 返回数组，`getStats(id)` 返回 fans 和 followed。
- `sdk.albums.get(id)` 返回 `{meta, items}`，items 为专辑曲目。`sdk.cloud.select(items, query, order)` 同步筛选已加载的网盘歌曲，可按 name、oldest、size、bitrate 排序。
- `sdk.recommendations.getDailySongs()`、`getRecommendedPlaylists()`、`getPrivateRoaming()` 返回数组。`getPrivateRadar()` 返回歌单或 null。`getHeartMode({songId, playlistId, count})` 接收一个选项对象，返回推荐曲目数组。
- `sdk.presentation.artists(song)` 格式化歌手。`songInfo(song, 320)` 提供 artistText、coverUrl 和 durationText。`time(seconds)` 格式化为分秒。`await sdk.coverColors.forSong(song, img)` 提取配色，取色失败时有默认色。

## 播放器

普通插件通过 `plugin.ui.music` 复用宿主会话。原版界面没有该会话。第三方主题在注册插件时可能尚未创建播放器，应在 mount 或用户操作时获取。避免自行创建第二个播放器。

```js
plugin.onLoad(({ ui }) => {
  const player = ui.music?.player;
  if (!player) return;
  const show = ({ song, playback }) => {
    console.log(song?.name || '空闲', playback.status);
  };
  show(player.getState());
  plugin.onUnload(player.subscribe(show));
});
```

`player.getState()` 同步返回快照。song 可能为 null，queue 为歌曲数组，source 表示队列来源，shuffle、repeatOne、loading 为布尔值。playback 包含 status、current、duration、volume 等字段。把快照作为只读数据。进度事件很频繁，昂贵操作应在曲目确实变化后执行。

| 任务 | 调用方式 |
| --- | --- |
| 读取或订阅 | `music.player.getState()`、`music.player.subscribe(fn)`。订阅返回取消函数，不会立即推送初始状态 |
| 播放一组歌曲 | 用户点击后调用 `await music.play(song, {queue: items, source: 'my-plugin'})`，会改变当前队列。先确认 song 存在 |
| 控制播放 | `await music.player.toggle()`，同一对象还提供 pause、resume、stop、previous、next |
| 跳转与音量 | `await music.player.seek(42)` 跳到第 42 秒。`await music.setVolume(0.6)` 将音量设为 60% |
| 调整队列 | `music.player.insertNext(song)` 传歌曲对象，`moveQueue(from, to)` 传从 0 开始的有效索引，另有 setShuffle 与 setRepeatOne |
| 当前曲库 | `await music.initialized` 等待初始化。`music.library.getState()` 查看 account、verified、liked 等，`load('liked')` 加载喜欢列表，`subscribe(fn)` 返回取消函数 |

时间单位容易混淆。歌曲元数据 `song.dt` 用毫秒，播放进度、跳转和歌词行时间用秒。本机统计 `ms` 用毫秒。音量范围是 0 到 1。

## 歌词

单独查询用 `await sdk.songs.getLyrics(song.id, {wordTimed: true})`。本地曲目传完整的本地歌曲对象。返回 lines、synced 和可选的 instrumental。逐字数据、翻译和罗马音都可能缺失。空数组也可能表示未收录。

读取当前界面已经加载的歌词可用以下函数。它不会改变歌词面板的显示状态。

```js
function currentLine() {
  const music = plugin.ui.music;
  if (!music) return null;
  const state = music.lyrics.getState();
  const { song, playback } = music.player.getState();
  if (!song || state.status !== 'ready' || !state.synced ||
      String(state.song?.id) !== String(song.id)) return null;
  const index = plugin.sdk.lyrics.activeIndex(state.lines, playback.current);
  return index < 0 ? null : state.lines[index];
}
```

- 行对象可包含 `time, text, translation, romanization, words`。逐字项为 `{text, time, endTime}`。纯文本没有有效时间轴。
- `music.lyrics.subscribe(fn)` 会立即通知当前状态，返回取消函数。准备处理 idle、loading、ready 和 error。主题可调用 `retry()` 重试。
- `music.lyrics.setVisible(true)` 控制该会话的歌词加载需求，无法替你渲染界面。普通插件不要关闭其他界面正在用的歌词会话。
- `sdk.lyrics.progress(line, seconds, nextTime)` 返回 0 到 1 的行内进度。第三方主题可用它绘制高亮。

## 歌单和账号

`await sdk.account.getCurrent()` 成功返回 `{userId, profile, account}`，未登录时可能拒绝并携带 `LOGIN_REQUIRED`。原版登录后重试。以下写操作都应由用户明确触发，失败后先刷新状态再决定是否重试。

| 任务 | 方法和注意事项 |
| --- | --- |
| 读取喜欢 | `sdk.playlists.getLiked()` 可能返回 null。`sdk.songs.getLikedIds()` 返回字符串 ID 数组。`sdk.songs.listLiked(options)` 返回歌曲数组 |
| 列出歌单 | `sdk.playlists.listByUser(userId, options)`、`listCreated(options)`、`listSubscribed(options)` 返回 items 与 more |
| 分批同步 | `sdk.playlists.syncTracks(id, onUpdate)` 的回调可能触发多次，包含 meta、songs、total、offset、complete。每次替换旧列表，避免重复追加。最终仍可能抛出 PLAYLIST_INCOMPLETE |
| 喜欢或关注 | `sdk.songs.setLiked(id, true)`、`sdk.artists.setFollowed(id, true)`、`sdk.playlists.subscribe(id, true)`。传 false 取消。这里的 subscribe 会改变歌单收藏状态 |
| 创建与编辑 | `sdk.playlists.create(name, {privacy: true})` 创建隐私歌单，名称去空白后 1 到 40 个字符，返回含 id 的对象。`addTrack(playlistId, songId)`、`removeTrack(playlistId, songId)` 修改自建歌单 |
| 删除歌单 | `sdk.playlists.remove(id)` 需要账号拥有该歌单。操作前展示名称并再次确认。「我喜欢的音乐」受保护，错误码 PLAYLIST_PROTECTED |
| 评论 | `sdk.comments.getHot(songId, options)`、`getLatest(songId, options)`、`getReplies(songId, commentId, options)`。写方法有 setLiked、send、reply、remove。发送或回复成功后也可能返回 null，避免重复提交 |

## 本机统计

```js
async function monthlySummary() {
  const { sdk } = plugin;
  await sdk.whenReady();
  const { userId } = await sdk.account.getCurrent();
  const report = sdk.listening.open(userId).period('month', new Date());
  if (report.failed) throw new Error('本机统计读取不完整');
  return {
    minutes: Math.floor(report.ms / 60000),
    top: report.tracks[0]?.name || '暂无记录',
    recentCount: sdk.recentTracks.list(userId).length
  };
}
```

统计仅反映当前电脑已记下的收听情况。不要将最近播放条目数当作播放次数。明确传入当前账号 ID，切换账号后重新获取读取器。不要把本地曲目的统计标识交给在线歌曲接口。

- `sdk.listening.dayKey(date)` 使用本地日期。`bounds(kind, date)` 返回含起点、不含终点的 start 和 end，周一为一周开始。
- `period(kind, date, selected)` 支持 week、month、year。selected 默认 0 表示整期，传 1 表示周期第一天。结果包含 ms、tracks、artists、hours、days、dates 等。
- `month(year, index, selected)` 的月份从 0 开始。比如三月传 2。`history()` 返回历史汇总，其中 tracks 为 Map。读取器没有写入或清空方法。

## 快捷键与设置

| 入口 | 常用操作 |
| --- | --- |
| `sdk.shortcuts.app` | `list()` 返回包含 id、label、binding、formatted、customized 的列表。用 `matches(id, event)` 匹配用户当前设置，避免写死按键 |
| `sdk.shortcuts.app.subscribe(fn)` | 订阅应用快捷键变化，返回取消函数。录制期间可用 `isCapturing()` 判断是否应跳过处理 |
| `sdk.shortcuts.app.set(id, binding)` | 写入包含 code、ctrl、alt、shift、meta 的组合，冲突或无效时抛错。用 `reset(id)` 恢复单项。修改前先征得用户同意 |
| `sdk.settings.getPlayback()`、`getNowPlaying()` | 读取宿主的播放偏好和外部输出设置。`setPlayback(patch)`、`setNowPlaying(patch)` 会修改宿主偏好。插件自己的选项请用 plugin.setConfig |
| `sdk.nowPlaying.getState()`、`subscribe(fn)` | 读取或监听当前输出状态，订阅立即通知并返回取消函数。在客户端内读取无需开启对外网页接口 |
| `sdk.localMusic.isLocal(song)`、`getLyrics(song)` | 区分本地曲目并读取其歌词。分享信息时避免把本地文件路径或包含路径的 ID 发给第三方 |

## 主题

参考 [ThemeDemo 的完整主题](ThemeDemo/main.js)。在 onLoad 中调用 `plugin.themes.register(definition)`。注册成功返回主题 ID，插件卸载时自动注销。查看已注册主题可用 `plugin.themes.list()` 或 `describe()`。

| 成员 | 约束 |
| --- | --- |
| `id` | 1 到 48 个字符，首位为英文字母或数字，其后可用字母、数字、点、短横线和下划线。保留 original、spotify、apple |
| `name, description` | 在控制中心展示的名称和说明 |
| `apiVersion` | 使用 `plugin.sdk.version`，注册时要求与宿主 SDK 数字版本一致 |
| `fields` | 可选设置字段。boolean、select、range 都需 label 和合法 default。select 需 options，range 需 min、max 和正数 step |
| `mount({root, sdk, music, theme})` | 在 root 这个 ShadowRoot 内渲染。返回清理函数，取消播放器、曲库、设置订阅并移除全局事件监听 |

先用 `theme.settings.get()` 读取初始值，再用 `theme.settings.subscribe(fn)` 订阅。调用 `theme.settings.set(key, value)` 会校验字段类型、选项和步进。主题切回原版前使用 `music.leave(() => plugin.ui.setMode('original'), {switching: true})` 处理播放交接。

## 权限

需要时在清单中声明 `"permissions": ["fs", "native"]`，并由用户在插件管理中分别授权。声明和授权缺一不可。权限按 slug 保存在本机，撤销后新的调用会被拒绝。共享页面环境没有恶意代码隔离能力。

| 接口 | 行为 |
| --- | --- |
| `plugin.fs.readDir('')`、`exists(path)` | 异步列出插件数据根目录的直接子项名称，或检查某个路径 |
| `mkdir(path)`、`rename(from, to)`、`remove(path)` | 创建目录、移动到未占用位置、删除文件或空目录。仅使用相对路径 |
| `readFileText(path)`、`writeFileText(path, text)` | UTF-8 读写。先创建父目录，写入会覆盖同名文件 |
| `readFile(path)`、`writeFile(path, data)` | 读取 Blob，写入可传 Blob、ArrayBuffer、Uint8Array 或字符串。单个文件最大 256 KiB |
| `await plugin.fs.watchDirectory(path, fn)` | 返回停止函数，约每秒轮询一次直接子项。变化后回调收到含 name、directory、size、modified 的列表 |
| `await plugin.native_plugin.getRegisteredAPIs()` | 枚举当前可用的系统、显示器和文本剪贴板接口 |
| `await plugin.native_plugin.call('display.primary')` | 返回主屏 width 和 height。另有 display.all、system.uptime、system.platform、clipboard.readText 和 clipboard.writeText |

[ApiDemo](ApiDemo/main.js) 演示如何验证读写、等待目录变化并在 finally 内清理。涉及剪贴板的操作应由用户主动触发。

## 排错

| 现象 | 优先检查 |
| --- | --- |
| 导入失败 | 单包只有一份 manifest.json，位于根目录或一级子目录。脚本与清单同层，文件名大小写一致。不要把整个 examples 目录作为插件导入 |
| 修改后无变化 | 「重新加载」会重试已读入的代码。改文件后使用「重新扫描」或自动重载。检查目录和压缩包是否存在同名 slug |
| 设置展开失败 | onConfig 需返回 HTML 元素。不要直接返回 HTML 字符串或配置对象 |
| 插件已加载但无播放器 | 检查 ui.mode 和 ui.music。在第三方主题中等 mount，在普通插件中可推迟到打开设置时读取 |
| 每次展开多响应一次 | 重复注册了监听。保存取消函数，在重复注册前和卸载时调用 |
| 主题不显示 | 检查 id 重复、apiVersion 类型、mount 是否为函数及加载状态。必要时用默认快捷键 Ctrl + Shift + O 恢复原版 |
| 参数、登录或网络报错 | TypeError 和 RangeError 先检查参数。LOGIN_REQUIRED 先登录。AbortError 可能来自账号切换，丢弃旧结果。网络写入失败不要自动重放 |

进一步核对实现可查看 [插件框架](https://github.com/Asumiv/NiceNCM/blob/v0.15.3/src/framework.js)、[本地加载器](https://github.com/Asumiv/NiceNCM/blob/v0.15.3/src/local-plugins.js)、[音乐 SDK 导出](https://github.com/Asumiv/NiceNCM/blob/v0.15.3/src/sdk/api.js) 和 [播放会话](https://github.com/Asumiv/NiceNCM/blob/v0.15.3/src/sdk/music.js)。
