import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { setImmediate as nextTurn } from 'node:timers/promises';

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const noop = () => {};
function dom(tag, props, ...children) {
  return { tag, ...props, children, append(child) { children.push(child); },
    replaceChildren(...items) { children.splice(0, children.length, ...items); } };
}

async function load(slug) {
  const manifest = JSON.parse(read(slug + '/manifest.json'));
  assert.equal(manifest.slug, slug);
  assert.equal(manifest.manifest_version, 1);
  const loads = [], cleanups = [], config = new Map();
  const plugin = {
    manifest, mainPlugin: {}, ui: { mode: 'original' },
    sdk: { version: 17, whenReady: async () => {}, presentation: { artists: song => song.ar[0].name } },
    themes: { register(theme) { plugin.theme = theme; } },
    onLoad(fn) { loads.push(fn); }, onUnload(fn) { cleanups.push(fn); },
    onConfig(fn) { plugin.panel = () => fn.call(plugin, plugin); },
    getConfig(key, fallback) { return config.has(key) ? config.get(key) : fallback; },
    setConfig(key, value) { config.set(key, value); },
    onAllPluginsLoaded: noop, unload() { for (const fn of cleanups.reverse()) fn(); }
  };
  for (const {file} of manifest.injects.Main) {
    assert.match(file, /^[\w.-]+\.js$/);
    vm.runInNewContext('"use strict";\n' + read(slug + '/' + file), { plugin, dom, console: {log:noop} });
  }
  assert.ok(loads.length);
  for (const fn of loads) await fn.call(plugin, plugin);
  return plugin;
}

test('正在听在原版显示提示，重开只订阅一次，卸载取消订阅', async () => {
  const p = await load('TrackPanel');
  assert.match(p.panel().textContent, /Spotify/);
  const listeners = new Set();
  let song = null;
  p.ui.music = { player: {
    getState: () => ({song}),
    subscribe(fn) { listeners.add(fn); return () => listeners.delete(fn); }
  } };
  const [output, label] = p.panel().children;
  assert.match(output.textContent, /尚未播放/);
  song = { name: '<一>', ar: [{ name: '歌手' }] };
  for (const fn of listeners) fn({song});
  assert.equal(output.textContent, '<一> · 歌手');
  label.children[0].checked = false;
  label.children[0].onchange();
  assert.equal(p.panel().children[0].textContent, '<一>');
  assert.equal(listeners.size, 1);
  p.unload();
  assert.equal(listeners.size, 0);
});

test('歌曲速查忽略迟到的请求，按实际数量翻页，卸载后不再绘制', async () => {
  const p = await load('SongSearch');
  const requests = [];
  p.sdk.songs = { search: (keyword, {offset}) => new Promise((resolve, reject) => {
    requests.push({keyword, offset, resolve, reject});
  }) };
  const [input, search, status, list, more] = p.panel().children;
  input.value = ' ';
  await search.onclick();
  assert.equal(requests.length, 0);
  input.value = '旧';
  const old = search.onclick();
  await nextTurn();
  input.value = '新';
  const current = search.onclick();
  await nextTurn();
  const song = {name:'<标题>', ar:[{name:'歌手'}]};
  requests[1].resolve({items:[song], more:true});
  await current;
  requests[0].resolve({items:[], more:false});
  await old;
  assert.equal(list.children[0].textContent, '<标题> · 歌手');
  assert.equal(more.hidden, false);
  const page = more.onclick();
  await nextTurn();
  assert.equal(requests[2].offset, 1);
  requests[2].reject({code:'LOGIN_REQUIRED'});
  await page;
  assert.match(status.textContent, /登录/);
  assert.equal(more.disabled, false);
  const retry = more.onclick();
  await nextTurn();
  assert.equal(requests[3].offset, 1);
  p.unload();
  requests[3].resolve({items:[song], more:false});
  await retry;
  assert.equal(list.children.length, 1);
});

test('插件自检只在手动操作时访问已授权接口', async () => {
  const p = await load('ApiDemo');
  assert.deepEqual(p.manifest.permissions, ['fs', 'native']);
  assert.equal(typeof p.mainPlugin.run, 'function');
  assert.equal(p.panel().tag, 'section');
  p.unload();
});

test('主题注册、挂载、渲染统计与清理监听', async () => {
  const p = await load('ThemeDemo');
  const nodes = new Map();
  const root = { querySelector(key) {
    if (!nodes.has(key)) nodes.set(key, {classList:{toggle:noop},style:{setProperty:noop}});
    return nodes.get(key);
  } };
  let listeners = 0;
  function subscribe() { listeners++; return () => listeners--; }
  const settings = {get:()=>({}), subscribe};
  const player = {getState:()=>({song:null, playback:{status:'paused'}}), subscribe};
  const library = {getState:()=>({account:{userId:'42'}}), subscribe, load:noop};
  const sdk = { presentation:p.sdk.presentation, recentTracks:{list:()=>[]},
    listening:{open(id) { assert.equal(id,'42'); return {period:()=>({ms:120000})}; } } };
  assert.equal(p.theme.apiVersion, 17);
  const dispose = p.theme.mount({root, sdk, theme:{settings}, music:{player,library,initialized:Promise.resolve()}});
  assert.equal(nodes.get('#td-minutes').textContent, '2 分钟');
  assert.equal(listeners, 3);
  dispose();
  assert.equal(listeners, 0);
});

test('SDK 手册里的清单、入口和 JavaScript 片段语法有效', () => {
  const text = read('SDK.md');
  assert.equal(JSON.parse(text.match(/```json\s+([\s\S]*?)```/)[1]).slug, 'HelloMusic');
  const blocks = [...text.matchAll(/```js\s+([\s\S]*?)```/g)];
  assert.ok(blocks.length >= 5);
  for (const [,source] of blocks) new vm.Script(source);
});
