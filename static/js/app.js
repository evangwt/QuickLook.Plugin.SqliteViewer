'use strict';

const $ = id => document.getElementById(id);
const paths = {
  history: 'M3 11a9 9 0 1 1 2.3 7M3 5v6h6M12 7v5l3 2',
  spark: 'M10 3c1.4 7 2.3 8 9 9-6.7 1-7.6 2-9 9-1.4-7-2.3-8-9-9 6.7-1 7.6-2 9-9ZM19 2v6m-3-3h6',
  database: 'M4 5.5a8 3.5 0 1 0 16 0 8 3.5 0 1 0-16 0M4 5.5v13a8 3.5 0 0 0 16 0v-13M4 12a8 3.5 0 0 0 16 0',
  lock: 'M7 10V7a5 5 0 1 1 10 0v3M6 10h12a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2M12 14v3',
  grid: 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M3 9h18M3 15h18M10 9v12',
  view: 'M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  columns: 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M9 3v18M15 3v18',
  terminal: 'm5 6 6 6-6 6m8 0h7',
  refresh: 'M20 10a8 8 0 1 0-1 6M20 4v6h-6',
  panel: 'M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2M9 4v16',
  search: 'M3 10.5a7.5 7.5 0 1 0 15 0 7.5 7.5 0 0 0-15 0M16 16l5 5',
  keyboard: 'M4 5h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2M6 9h.1M10 9h.1M14 9h.1M18 9h.1M6 12h.1M10 12h.1M14 12h.1M18 12h.1M9 15h6',
  monitor: 'M4 4h16a2 2 0 0 1 2 2v10H2V6a2 2 0 0 1 2-2M12 16v4M8 20h8',
  moon: 'M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10Z',
  sun: 'M7 12a5 5 0 1 0 10 0 5 5 0 1 0-10 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1',
  copy: 'M10 9h9a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-9a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2M15 6V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h.5',
  download: 'M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4',
  play: 'M6 4v16l14-8Z', close: 'm6 6 12 12M6 18 18 6',
  right: 'm9 6 6 6-6 6', left: 'm15 6-6 6 6 6', down: 'm6 9 6 6 6-6',
  first: 'M5 5v14m13-13-6 6 6 6', last: 'M19 5v14M6 6l6 6-6 6',
  key: 'M11 12a5.5 5.5 0 1 1 2 2L6 21H3v-4zM17 7h.01',
  text: 'M4 7V4h16v3M12 4v16M8 20h8',
  number: 'M10 3 6 21M18 3l-4 18M4 9h17M3 15h17',
  binary: 'M8 4H5v16h3M16 4h3v16h-3M10 12h4',
  calendar: 'M4 5h16v16H4zM4 10h16M8 3v4m8-4v4',
  sort: 'm8 9 4-4 4 4m-8 6 4 4 4-4', asc: 'M12 20V4m-6 6 6-6 6 6', desc: 'M12 4v16m-6-6 6 6 6-6',
  spinner: 'M21 12a9 9 0 1 1-9-9', error: 'M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M12 7v6m0 4v.1'
};
function icon(name) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  const path = document.createElementNS(ns, 'path');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('class', name);
  path.setAttribute('d', paths[name]);
  svg.append(path);
  return svg;
}
function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
document.querySelectorAll('[data-icon]').forEach(el => el.prepend(icon(el.dataset.icon)));
const host = window.chrome?.webview;
const narrow = matchMedia('(max-width:780px)');
const systemDark = matchMedia('(prefers-color-scheme: dark)');
const tabs = [...document.querySelectorAll('[data-tab]')];
const folded = new Set();
const num = n => n.toLocaleString('zh-CN');
const displayName = name => name || '""';
function bytes(n) {
  const i = Math.min(4, Math.floor(Math.log2(Math.max(1, n)) / 10));
  return Number((n / 1024 ** i).toFixed(1)) + ' ' + ['B', 'KB', 'MB', 'GB', 'TB'][i];
}
let objects = [], selected = null, tab = 'page', result = null, cell = null;
let page = 1, pageCount = 1, sort = null, desc = false, sqlDraft = '', scrollLeft = 0;
let sortName = null;
let serial = 0, pending = null, loadingTimer, filterTimer, toastTimer, theme = 0;
const completion = setupCompletion($('sql'), $('suggestions'), {
  context: () => ({objects, selected, busy: !!pending}),
  request: name => {
    const id = ++serial;
    host.postMessage({action: 'schema', id, name});
    return id;
  },
  icon
});
function setTheme() {
  document.documentElement.dataset.theme = (theme === 0 ? systemDark.matches : theme === 2) ? 'dark' : 'light';
  $('theme').replaceChildren(icon(['monitor', 'sun', 'moon'][theme]));
  $('theme').title = ['跟随系统，切换到浅色', '浅色，切换到深色', '深色，切换到跟随系统'][theme];
}
$('theme').onclick = () => { theme = (theme + 1) % 3; setTheme(); };
systemDark.addEventListener('change', setTheme);
setTheme();

function sidebar(show) {
  document.body.classList.toggle('collapsed', !show);
  $('toggle').setAttribute('aria-expanded', show);
  document.querySelector('main').inert = show && narrow.matches;
}
function toggleSidebar() { sidebar(document.body.classList.contains('collapsed')); }
$('toggle').onclick = $('shade').onclick = toggleSidebar;
narrow.addEventListener('change', () => sidebar(!narrow.matches));
sidebar(!narrow.matches);

function drawObjects() {
  const term = $('findObject').value.toLowerCase();
  const items = objects.filter(item => item.name.toLowerCase().includes(term));
  const list = $('objects');
  const scroll = list.scrollTop;
  list.replaceChildren();
  if (!items.length) list.append(node('p', objects.length ? '没有匹配的表或视图' : '没有表或视图'));
  for (const type of ['table', 'view']) {
    const group = items.filter(item => item.type === type);
    if (!group.length) continue;
    const open = !!term || !folded.has(type);
    const heading = node('button', type === 'view' ? '视图' : '数据表', 'group');
    heading.prepend(icon(open ? 'down' : 'right'));
    heading.append(node('small', num(group.length)));
    heading.setAttribute('aria-expanded', open);
    heading.onclick = () => {
      if (open) folded.add(type);
      else folded.delete(type);
      if (term) $('findObject').value = '';
      drawObjects();
    };
    list.append(heading);
    if (!open) continue;
    const fragment = document.createDocumentFragment();
    for (const item of group) {
      const button = node('button', undefined, 'object');
      button.title = displayName(item.name);
      button.append(icon(type === 'view' ? 'view' : 'grid'), node('span', button.title, 'ellipsis'));
      button.setAttribute('aria-current', selected === item);
      button.onclick = () => {
        if (narrow.matches) sidebar(false);
        selectObject(item);
        load('page');
      };
      fragment.append(button);
    }
    list.append(fragment);
  }
  list.scrollTop = scroll;
}
function selectObject(item) {
  if (item !== selected) {
    scrollLeft = 0;
    page = 1;
    sort = null;
    sortName = null;
    desc = false;
    $('filter').value = '';
    selected = item;
    const name = item?.name;
    const sample = item ? 'SELECT * FROM "' + name.replaceAll('"', '""') + '"\nLIMIT 100;' : '';
    if (!$('sql').value.trim() || $('sql').value === sqlDraft) $('sql').value = sample;
    sqlDraft = sample;
  }
  $('title').textContent = $('title').title = item ? displayName(item.name) : 'SQLite';
  $('filter').placeholder = item?.type === 'view' ? '筛选视图中的记录' : '筛选当前表中的记录';
  drawObjects();
}
$('findObject').oninput = drawObjects;
$('findObject').onkeydown = event => {
  if (event.key === 'Enter' && !event.isComposing) $('objects').querySelector('.object')?.click();
};

function status(name, title, message = '', action = '', retry = null) {
  $('status').hidden = false;
  $('statusIcon').dataset.icon = name;
  $('statusIcon').replaceChildren(icon(name));
  $('statusTitle').textContent = title;
  $('message').textContent = message;
  $('recover').hidden = !retry;
  $('recover').textContent = action;
  $('recover').onclick = retry;
}
function resetGrid() {
  result = cell = null;
  $('grid').replaceChildren();
  $('summary').textContent = $('schemaSummary').textContent = '';
  $('copy').disabled = $('export').disabled = $('status').hidden = $('pager').hidden = true;
  $('viewport').scrollTo(0, 0);
  closeMenu();
}
function cancel() {
  clearTimeout(filterTimer);
  clearTimeout(loadingTimer);
  if (pending) host?.postMessage({ action: 'cancel', id: ++serial });
  pending = null;
  $('run').disabled = false;
}
function send(request) {
  completion.reset(request.action === 'catalog');
  cancel();
  resetGrid();
  if (!host) {
    status('error', '未连接到 QuickLook', '请在 QuickLook 中打开 SQLite 文件');
    return;
  }
  pending = { ...request, id: ++serial };
  $('run').disabled = request.action === 'query';
  loadingTimer = setTimeout(() => {
    status('spinner', '正在读取', '', '取消', () => {
      cancel();
      status('grid', '已取消', '', '重试', () => send(request));
    });
  }, 160);
  host.postMessage(pending);
}
function catalog() { send({action: 'catalog'}); }
function receive({data}) {
  if (data.ai || data.session) return;
  if (data.notice) { toast(data.notice); return; }
  if (completion.receive(data)) return;
  if (!pending || pending.id !== data.id) return;
  const request = pending;
  pending = null;
  clearTimeout(loadingTimer);
  $('run').disabled = false;
  if (data.error) {
    if (request.action === 'page' && request.size > 1 && data.overLimit) {
      const smaller = Math.max(1, Math.floor(request.size / 2));
      status('error', '当前页内容过多', '', '每页显示 ' + smaller + ' 行', () => {
        if (!$('size').querySelector('option[value="' + smaller + '"]'))
          $('size').prepend(new Option(smaller + ' 行 / 页', smaller));
        $('size').value = smaller;
        page = 1;
        load('page');
      });
      return;
    }
    status('error', request.action === 'query' ? '查询失败' : '无法读取', data.error, '重试',
      () => request.action === 'query' ? run() : send(request));
    return;
  }
  const value = data.data;
  if (request.action === 'catalog') {
    $('fileName').textContent = $('fileName').title = value.file;
    $('fileSize').textContent = bytes(value.bytes);
    const previous = selected;
    objects = value.objects;
    if (sessions.restoreCatalog()) return;
    const match = previous && objects.find(o => o.name === previous.name && o.type === previous.type);
    if (match) selected = match;
    selectObject(match || objects[0] || null);
    load(tab);
    return;
  }
  if (request.action === 'schema' || request.action === 'page') completion.remember(request.name, value.columns);
  if (request.action === 'page' && sortName !== null) {
    const index = value.columns.findIndex(c => c.name === sortName);
    sort = index < 0 ? null : index;
    if (index < 0) { sortName = null; desc = false; }
  }
  if (request.action === 'schema') drawSchema(value.columns);
  else drawResult(value);
  sessions.restoreGrid(request);
}
function load(nextTab) {
  cancel();
  resetGrid();
  tab = nextTab;
  tabs.forEach(button => {
    button.setAttribute('aria-pressed', button.dataset.tab === tab);
    button.disabled = !selected && button.dataset.tab !== 'query';
  });
  $('editor').hidden = $('run').hidden = $('assistant').hidden = $('queryHint').hidden = tab !== 'query';
  $('schemaSummary').hidden = tab !== 'schema';
  $('filterWrap').hidden = tab !== 'page';
  $('filter').disabled = !selected;
  $('export').title = tab === 'page' ? '导出当前页 CSV (Ctrl+E)' : '导出结果 CSV (Ctrl+E)';
  $('export').querySelector('span').textContent = tab === 'page' ? '导出本页' : '导出 CSV';
  $('copyPage').textContent = tab === 'page' ? '复制当前页' : '复制全部结果';
  if (tab === 'query') {
    status('terminal', '运行查询', 'Ctrl + Enter');
    $('sql').focus();
  } else if (!selected) status('database', '数据库中没有表或视图');
  else if (tab === 'schema') send({action: tab, name: selected.name});
  else send({action: tab, name: selected.name, page, size: +$('size').value, sort, sortName, desc, filter: $('filter').value});
  sessions.changed();
}
function run() {
  const sql = $('sql').value.trim();
  if (sql) send({action: 'query', sql});
  else load('query');
}
for (const button of tabs) button.onclick = () => { if (tab !== button.dataset.tab) load(button.dataset.tab); };
$('run').onclick = run;
$('refresh').onclick = catalog;
$('sql').oninput = () => {
  cancel();
  resetGrid();
  status('terminal', '运行查询', 'Ctrl + Enter');
};
function applyFilter() { page = 1; load('page'); }
$('filter').oninput = event => {
  cancel();
  resetGrid();
  if (!event.isComposing) filterTimer = setTimeout(applyFilter, 280);
};
$('filter').onkeydown = event => { if (event.key === 'Enter' && !event.isComposing) applyFilter(); };

function fieldIcon(column) {
  if (column.primaryKey) return 'key';
  if (!column.type) return 'columns';
  if (/int|real|numeric|decimal|float|double/i.test(column.type)) return 'number';
  if (/date|time/i.test(column.type)) return 'calendar';
  if (/blob/i.test(column.type)) return 'binary';
  return 'text';
}
function header(column, index) {
  const th = node('th');
  th.scope = 'col';
  const control = tab === 'page' ? node('button') : node('div', undefined, 'field');
  if (tab !== 'schema') control.append(icon(fieldIcon(column)));
  control.append(node('span', displayName(column.name), 'ellipsis'));
  control.title = [column.name, column.type, column.primaryKey && '主键'].filter(Boolean).join(' · ');
  if (tab === 'page') {
    const active = sort === index;
    const arrow = icon(active ? (desc ? 'desc' : 'asc') : 'sort');
    arrow.classList.add('sort');
    control.append(arrow);
    if (active) th.setAttribute('aria-sort', desc ? 'descending' : 'ascending');
    control.title += active && desc ? ' · 取消排序' : active ? ' · 降序' : ' · 升序';
    control.onclick = () => {
      sort = active && desc ? null : index;
      sortName = sort === null ? null : column.name;
      desc = active && !desc;
      page = 1;
      load('page');
    };
  }
  th.append(control);
  return th;
}
function drawSchema(columns) {
  const names = ['字段名', '类型', '主键', '非空', '默认值', '生成列'];
  const rows = columns.map(c => [c.name, c.type || '—', c.primaryKey ? 'PK ' + c.primaryKey : '—',
    c.notNull ? '是' : '—', c.defaultValue ?? '—', c.generated ? '是' : '—']);
  $('schemaSummary').textContent = num(columns.length) + ' 个字段';
  drawResult({columns: names.map(name => ({name})), rows, total: rows.length});
}
function textOf(value) {
  if (value === null) return 'NULL';
  if (typeof value !== 'object') return String(value);
  if ('blob' in value) return 'BLOB · ' + bytes(value.blob);
  return value.text + '…';
}
function drawResult(value) {
  result = value;
  const {columns, rows, total, pageSize, truncated} = value;
  const paginated = tab === 'page';
  if (paginated) {
    page = value.page;
    pageCount = Math.max(1, Math.ceil(total / pageSize));
    $('size').title = pageSize < +$('size').value ? '字段较多，每页最多 ' + pageSize + ' 行' : '';
    $('page').value = page;
    $('page').size = String(pageCount).length + 1;
    $('pages').textContent = num(pageCount);
    $('first').disabled = $('prev').disabled = page <= 1;
    $('next').disabled = $('last').disabled = page >= pageCount;
    $('pager').hidden = total === 0;
  }
  const start = paginated ? (page - 1) * pageSize : 0;
  const count = paginated && total > rows.length ? num(start + 1) + '–' + num(start + rows.length) + ' / ' : '';
  const summary = tab === 'schema' ? '表结构' : count + num(total) + ' 行  ·  ' + num(columns.length) + ' 列';
  $('summary').textContent = $('summary').title = (truncated ? '仅显示前 ' : '') + summary;
  $('status').hidden = true;
  $('copy').disabled = $('export').disabled = !rows.length;
  const grid = $('grid');
  const head = grid.createTHead().insertRow();
  head.append(node('th', '#'), ...columns.map(header));
  const body = grid.createTBody();
  let abbreviated = false;
  for (let r = 0; r < rows.length; r++) {
    const row = body.insertRow();
    row.insertCell().textContent = start + r + 1;
    for (const value of rows[r]) {
      const td = row.insertCell();
      if (value === null) td.className = 'null';
      if (value === '') td.className = 'empty';
      if (value !== null && typeof value === 'object') {
        td.className = 'blob' in value ? 'blob' : 'clipped';
        abbreviated = true;
      }
      const text = textOf(value);
      td.textContent = value === '' ? '空字符串' : text.slice(0, 500).replace(/[\n\r\t]/g, ' ');
      if (text.length > 32 || /[\n\r\t]/.test(text)) td.title = text.slice(0, 256) + (text.length > 256 ? '…' : '');
    }
  }
  if (abbreviated) $('summary').textContent += ' · 含预览值';
  if (paginated) $('viewport').scrollLeft = scrollLeft;
  if (!rows.length) {
    if (paginated && $('filter').value) status('search', '没有匹配的记录', '', '清除筛选', clearFilter);
    else status('grid', tab === 'query' ? '查询结果为空' : '暂无记录');
  }
}
function clearFilter() {
  $('filter').value = '';
  applyFilter();
}
function go(target) {
  $('page').value = page;
  if (!Number.isInteger(target) || target < 1 || target > pageCount || target === page) return;
  page = target;
  load('page');
}
$('first').onclick = () => go(1);
$('prev').onclick = () => go(page - 1);
$('next').onclick = () => go(page + 1);
$('last').onclick = () => go(pageCount);
$('page').onfocus = () => $('page').select();
$('page').onchange = () => go(Number($('page').value));
$('page').onkeydown = e => {
  if (e.key === 'Enter') $('page').blur();
  if (e.key === 'Escape') { $('page').value = page; $('page').blur(); }
};
$('size').onchange = () => { page = 1; load('page'); };

$('viewport').onscroll = () => {
  if (result && tab === 'page') scrollLeft = $('viewport').scrollLeft;
};
function selectCell(r, c) {
  const el = $('grid').tBodies[0]?.rows[r]?.cells[c + 1];
  if (!el || c < 0) return;
  if (cell) {
    cell.el.classList.remove('selected');
    cell.el.parentNode.classList.remove('current');
  }
  cell = {r, c, el};
  el.classList.add('selected');
  el.parentNode.classList.add('current');
  $('viewport').focus({preventScroll: true});
  el.scrollIntoView({block: 'nearest', inline: 'nearest'});
}
$('grid').onclick = event => {
  const td = event.target.closest('td');
  if (td) selectCell(td.parentNode.sectionRowIndex, Math.max(0, td.cellIndex - 1));
};
$('grid').ondblclick = event => { if (cell && event.target.closest('td')) inspect(); };
$('viewport').onkeydown = event => {
  if (!result?.rows.length || event.target !== $('viewport')) return;
  if (event.key === 'Enter' && cell && !event.ctrlKey && !event.metaKey) {
    event.preventDefault();
    inspect();
    return;
  }
  const delta = { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowDown: [1, 0], ArrowUp: [-1, 0] }[event.key];
  if (!delta) return;
  event.preventDefault();
  if (!cell) selectCell(0, 0);
  else selectCell(cell.r + delta[0], cell.c + delta[1]);
};
function dialog(title, shortcuts) {
  $('dialogTitle').textContent = title;
  $('shortcuts').hidden = !shortcuts;
  $('value').hidden = $('copyValue').hidden = shortcuts;
  $('dialog').showModal();
}
function inspect() {
  const value = result.rows[cell.r][cell.c];
  $('value').textContent = value === '' ? '空字符串' : textOf(value);
  const suffix = value?.text !== undefined ? ' · 已截断' : '';
  dialog(displayName(result.columns[cell.c].name) + suffix, false);
}
$('keys').onclick = () => dialog('快捷键', true);
$('close').onclick = () => $('dialog').close();

function toast(text) {
  clearTimeout(toastTimer);
  $('toast').textContent = text;
  $('toast').hidden = false;
  toastTimer = setTimeout(() => { $('toast').hidden = true; }, 1800);
}
function closeMenu() {
  $('copyList').hidden = true;
  $('copy').setAttribute('aria-expanded', false);
}
function openMenu() {
  if (!$('copyList').hidden) { closeMenu(); return; }
  $('copyCell').disabled = $('copyRow').disabled = !cell;
  $('copyList').hidden = false;
  $('copy').setAttribute('aria-expanded', true);
  $('copyList').querySelector('button:enabled').focus();
}
$('copy').onclick = openMenu;
document.addEventListener('click', event => { if (!event.target.closest('.copy-options')) closeMenu(); });
document.addEventListener('focusin', event => { if (!event.target.closest('.copy-options')) closeMenu(); });
async function copy(text) {
  const fromMenu = !$('copyList').hidden;
  closeMenu();
  if ($('dialog').open) $('dialog').close();
  if (fromMenu) $('viewport').focus({preventScroll: true});
  try {
    await navigator.clipboard.writeText(text);
    toast('已复制');
  } catch { toast('无法访问剪贴板'); }
}
function copyCell() { if (cell) copy(textOf(result.rows[cell.r][cell.c])); }
$('copyCell').onclick = $('copyValue').onclick = copyCell;
$('copyRow').onclick = () => copy(result.rows[cell.r].map(textOf).join('\t'));
function matrix() { return [result.columns.map(c => c.name), ...result.rows]; }
$('copyPage').onclick = () => copy(matrix().map(row => row.map(textOf).join('\t')).join('\r\n'));

function csvField(value) {
  let text = value === null ? '' : textOf(value);
  // Prevent spreadsheet applications from evaluating text as formulas.
  if (/^\s*[=+@-]/.test(text) && !/^-?\d+(\.\d+)?([eE][+-]?\d+)?$/.test(text)) text = "'" + text;
  return '"' + text.replaceAll('"', '""') + '"';
}
function exportCsv() {
  if (!result?.rows.length) return;
  const csv = matrix().map(row => row.map(csvField).join(',')).join('\r\n');
  const name = tab === 'query' ? 'query' : selected.name + (tab === 'schema' ? '-schema' : '-p' + page);
  host.postMessage({action: 'export', name: name.replace(/[\\/:*?"<>|\x00-\x1f]/g, '_').slice(0, 120), csv});
}
$('export').onclick = exportCsv;
document.addEventListener('keydown', event => {
  if (event.isComposing) return;
  const key = event.key.toLowerCase();
  // QuickLook owns reload and fullscreen. Avoid a second WebView navigation.
  if (key === 'f5' || key === 'f11') { event.preventDefault(); return; }
  if (document.querySelector('dialog[open]')) return;
  const ctrl = event.ctrlKey || event.metaKey;
  const editing = event.target.matches('input, textarea');
  if (key === 'escape') {
    if (event.defaultPrevented) return;
    if (!$('copyList').hidden) { closeMenu(); $('copy').focus(); }
    else if (event.target === $('filter') && $('filter').value) clearFilter();
    else if (event.target === $('findObject') && $('findObject').value) { $('findObject').value = ''; drawObjects(); }
    else if (editing) event.target.blur();
    else if (narrow.matches) sidebar(false);
    return;
  }
  if (ctrl && key === 'k') {
    sidebar(true);
    $('findObject').focus();
    $('findObject').select();
  } else if (ctrl && key === 'b') toggleSidebar();
  else if (ctrl && key === 'f' && selected) {
    if (narrow.matches) sidebar(false);
    if (tab !== 'page') load('page');
    $('filter').focus();
    $('filter').select();
  } else if (ctrl && key === 'e') exportCsv();
  else if (ctrl && key === 'c' && !editing && cell) copyCell();
  else if (ctrl && key === 'enter' && tab === 'query') run();
  else if (ctrl && key === 'r') catalog();
  else return;
  event.preventDefault();
});

const assistant = setupAssistant(host, () => selected?.name);
const sessions = setupSessions(host, assistant);
host?.addEventListener('message', receive);
sessions.open();
