// 一个插件实例只订阅一次。每次展开设置，控制中心都会要求创建新面板。
let player, unsubscribe, output;
let showArtist;

function render({ song }) {
  if (!output) return;
  output.textContent = !song ? '尚未播放歌曲' :
    showArtist ? song.name + ' · ' + plugin.sdk.presentation.artists(song) : song.name;
}

plugin.onLoad(() => {
  showArtist = plugin.getConfig('showArtist', true);
});

plugin.onConfig(() => {
  player = plugin.ui.music?.player;
  unsubscribe?.();
  unsubscribe = null;
  output = dom('p', { style: { overflowWrap: 'anywhere' } });
  if (!player) {
    output.textContent = '当前没有主题播放会话，请切换到 Spotify 或 Apple Music 后再打开。';
    return output;
  }

  const initial = player.getState();
  render(initial);
  let previous = initial.song;
  unsubscribe = player.subscribe(state => {
    if (state.song === previous) return;
    previous = state.song;
    render(state);
  });
  const toggle = dom('input', { type: 'checkbox', checked: showArtist });
  toggle.onchange = () => {
    showArtist = toggle.checked;
    render(player.getState());
    try { plugin.setConfig('showArtist', showArtist); }
    catch (_) { output.textContent += '（选项仅本次生效）'; }
  };
  return dom('section', {}, output, dom('label', {}, toggle, ' 显示歌手'));
});

plugin.onUnload(() => {
  unsubscribe?.();
  output = null;
});
