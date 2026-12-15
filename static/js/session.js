'use strict';

function setupSessions(host, assistant) {
  const dialog = $('sessionDialog'), remember = $('remember'), editor = $('sql');
  const viewport = $('viewport'), list = $('objects'), button = $('sessionButton');
  let ready = false, enabled = true, draft, grid, last, queued = false;
  let firstCatalog = true, confirming = false, saving = false, mode = -1;

  function snapshot() {
    // Explicit allowlist. Never serialize result rows, model settings or password inputs.
    return JSON.stringify({
      version: 1, name: selected?.name, type: selected?.type, tab,
      sql: editor.value === sqlDraft ? null : editor.value,
      start: editor.selectionStart, end: editor.selectionEnd, editorTop: editor.scrollTop,
      filter: $('filter').value, find: $('findObject').value, page, size: +$('size').value, sortName, desc,
      left: viewport.scrollLeft, top: viewport.scrollTop, row: cell?.r, column: cell?.c,
      sidebarTop: list.scrollTop, folded: [...folded], theme,
      collapsed: !narrow.matches && document.body.classList.contains('collapsed'),
      ai: assistant.snapshot()
    });
  }

  function changed() {
    if (!ready || !enabled || saving || queued) return;
    queued = true;
    queueMicrotask(() => {
      queued = false;
      if (!ready || !enabled || saving || (grid && pending?.id === grid.id)) return;
      const state = snapshot();
      if (last === state) return;
      last = state;
      host.postMessage({action: 'session.save', state});
    });
  }

  function restoreCatalog() {
    if (!firstCatalog) return false;
    firstCatalog = false;
    const saved = draft;
    draft = null;
    const match = saved && objects.find(o => o.name === saved.name && o.type === saved.type);
    if (saved) {
      theme = saved.theme;
      setTheme();
      sidebar(!narrow.matches && !saved.collapsed);
      if (match) {
        $('findObject').value = saved.find;
        for (const group of saved.folded) folded.add(group);
      }
    }
    selectObject(match || objects[0] || null);
    if (saved) {
      if (saved.sql !== null) editor.value = saved.sql;
      editor.setSelectionRange(saved.start, saved.end);
      assistant.restore(saved.ai);
      if (match) {
        page = saved.page;
        if (![...$('size').options].some(o => +o.value === saved.size))
          $('size').prepend(new Option(saved.size + ' 行 / 页', saved.size));
        $('size').value = saved.size;
        sortName = saved.sortName;
        desc = saved.desc;
        $('filter').value = saved.filter;
        list.scrollTop = saved.sidebarTop;
      }
    }
    load(saved?.tab === 'query' ? 'query' : match ? saved.tab : 'page');
    if (saved) {
      editor.scrollTop = saved.editorTop;
      if (match && pending) grid = {id: pending.id, saved};
      toast(match || saved.name == null ? '已恢复上次会话' : '原表已不存在，已保留查询草稿');
    }
    last = snapshot();
    ready = true;
    button.disabled = false;
    return true;
  }

  function restoreGrid(request) {
    if (grid && grid.id === request.id) {
      const {row, column, left, top} = grid.saved;
      if (Number.isInteger(row) && Number.isInteger(column)) selectCell(row, column);
      viewport.scrollTo(left, top);
    }
    grid = null;
    changed();
  }

  function reset() {
    ready = false;
    grid = null;
    cancel();
    folded.clear();
    selected = null;
    page = 1;
    scrollLeft = 0;
    sortName = sort = null;
    desc = false;
    $('size').value = '100';
    editor.value = sqlDraft = $('filter').value = $('findObject').value = '';
    assistant.restore(null);
    selectObject(objects[0] || null);
    list.scrollTop = 0;
    load('page');
    last = snapshot();
    ready = true;
  }

  function updateDialog(discard = false) {
    confirming = discard;
    $('sessionError').hidden = true;
    $('sessionChoice').hidden = discard;
    $('sessionTitle').textContent = discard ? '放弃当前会话？' : '当前文件的会话';
    $('sessionNote').textContent = discard ? '清除本文件的 SQL 草稿、AI 提问和浏览位置，返回初始页面。此操作无法撤销。'
      : remember.checked ? '在本机加密保存 SQL 草稿、AI 提问和浏览位置。恢复时不会执行查询。'
      : enabled ? '关闭后会删除已保存的会话，当前页面保持不变。' : '切换文件或关闭预览后，不保留本次内容。';
    $('discard').hidden = discard;
    $('sessionCancel').hidden = !discard && remember.checked === enabled;
    $('sessionConfirm').textContent = discard ? '确认放弃' : remember.checked === enabled ? '完成' : enabled ? '关闭并清除' : '开启恢复';
    $('sessionConfirm').classList.toggle('danger', discard || (enabled && !remember.checked));
    if (discard) $('sessionCancel').focus();
  }
  button.onclick = () => {
    remember.checked = enabled;
    updateDialog();
    dialog.showModal();
  };
  remember.onchange = () => updateDialog();
  $('discard').onclick = () => updateDialog(true);
  $('sessionClose').onclick = $('sessionCancel').onclick = () => dialog.close();
  $('sessionConfirm').onclick = () => {
    if (saving) return;
    if (!confirming && enabled === remember.checked) return dialog.close();
    const action = confirming ? 'discard' : remember.checked ? 'enable' : 'disable';
    saving = true;
    host.postMessage({action: 'session.' + action, state: action === 'enable' ? snapshot() : null});
  };

  function error() {
    button.classList.add('failed');
    button.title = '会话保存失败，请检查目录权限';
    if (dialog.open) {
      $('sessionError').textContent = '无法更新会话，请检查目录权限';
      $('sessionError').hidden = false;
    } else toast(button.title);
  }
  host?.addEventListener('message', ({data}) => {
    if (!data.session) return;
    saving = false;
    if (data.session === 'error') return error();
    if (data.session === 'open' || data.session === 'unavailable') {
      enabled = !!data.data?.enabled;
      if (data.data?.state) {
        try {
          draft = JSON.parse(data.data.state);
          if (draft.version !== 1 || !Array.isArray(draft.folded)) throw new Error();
        } catch { draft = null; enabled = false; }
      }
      if (data.session === 'unavailable' || (data.data?.state && !draft)) {
        button.classList.add('failed');
        button.title = '上次会话无法读取，请重新开启恢复';
        toast(button.title);
      }
      catalog();
      return;
    }
    dialog.close();
    button.classList.remove('failed');
    button.title = '会话设置';
    if (data.session === 'discard') {
      reset();
      toast('已放弃会话');
    } else {
      enabled = data.session === 'enable';
      last = snapshot();
      toast(enabled ? '已开启自动恢复' : '已关闭恢复并清除会话');
    }
  });

  // Scope Enter/Space, arrows and Escape independently. The host handles key-up
  // for Escape and arrows, so it must know the focus state before the key-down.
  function focus() {
    const target = document.activeElement;
    const modal = !!document.querySelector('dialog[open]');
    const input = target?.matches('input,textarea,select');
    const menu = !$('copyList').hidden;
    const gridFocus = target === viewport;
    const control = modal || input || gridFocus || target?.matches('button');
    const dismiss = modal || input || menu || (narrow.matches && !document.body.classList.contains('collapsed'));
    const next = (control ? 1 : 0) | (modal || input || gridFocus || menu ? 2 : 0) | (dismiss ? 4 : 0);
    if (mode !== next) host?.postMessage({action: 'focus', mode: mode = next});
  }
  for (const type of ['focusin', 'focusout', 'click', 'keydown', 'close'])
    document.addEventListener(type, () => queueMicrotask(focus), true);
  for (const element of [editor, $('findObject'), $('filter'), $('prompt'), $('aiSchema')])
    element.addEventListener('input', changed);
  for (const el of [viewport, editor, list]) el.addEventListener('scroll', changed);
  document.addEventListener('selectionchange', () => { if (document.activeElement === editor) changed(); });
  document.addEventListener('click', changed);
  document.addEventListener('keydown', changed);
  return {
    open() {
      if (!host) return catalog();
      host.postMessage({action: 'session.open'});
      focus();
    },
    restoreCatalog, restoreGrid, changed
  };
}
