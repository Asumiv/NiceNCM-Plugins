let generation = 0;
plugin.onLoad(() => {
  plugin.onUnload(() => { generation++; });
});

plugin.onConfig(({ sdk }) => {
  generation++;
  const input = dom('input', { type: 'search', maxLength: 200, placeholder: '输入歌曲名或歌手',
    'aria-label': '搜索关键词', style: { padding: '7px', maxWidth: '100%' } });
  const search = dom('button', { type: 'button', class: 'cc-action', textContent: '搜索' });
  const more = dom('button', { type: 'button', class: 'cc-action', textContent: '加载更多', hidden: true });
  const status = dom('p', { role: 'status' });
  const list = dom('ol', { style: { paddingLeft: '24px', overflowWrap: 'anywhere' } });
  let keyword = '', offset = 0;

  async function load(append) {
    // 新搜索、重开设置或卸载后，迟到的请求不能覆盖当前结果。
    const request = ++generation;
    if (!append) {
      keyword = input.value.trim();
      offset = 0;
      list.replaceChildren();
      more.hidden = true;
    }
    if (!keyword) { status.textContent = '请先输入关键词'; return; }
    more.disabled = true;
    status.textContent = '正在搜索…';
    try {
      await sdk.whenReady();
      if (request !== generation) return;
      const page = await sdk.songs.search(keyword, { limit: 5, offset });
      if (request !== generation) return;
      for (const song of page.items) {
        const title = song.name || '未命名歌曲';
        list.append(dom('li', { textContent: title + ' · ' + sdk.presentation.artists(song) }));
      }
      offset += page.items.length;
      more.hidden = !page.more || !page.items.length;
      status.textContent = offset ? '已显示 ' + offset + ' 首' : '没有搜索结果';
    } catch (error) {
      if (request !== generation) return;
      status.textContent = error.code === 'LOGIN_REQUIRED' ? '请先在原版界面登录' : '搜索失败，请重试';
    } finally {
      if (request === generation) more.disabled = false;
    }
  }
  search.onclick = () => load(false);
  more.onclick = () => load(true);
  input.onkeydown = event => {
    if (event.key === 'Enter' && !event.isComposing) {
      event.preventDefault();
      load(false);
    }
  };
  return dom('section', {}, input, search, status, list, more);
});
