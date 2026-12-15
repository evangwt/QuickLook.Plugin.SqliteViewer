'use strict';

// Tokenize only the parts needed for completion. Never execute the editor text here.
function completionContext(sql, caret, objects, selected, manual) {
  const pattern = /--[^\n]*|\/\*[\s\S]*?(?:\*\/|$)|'(?:''|[^'])*'?|"(?:""|[^"])*"?|`(?:``|[^`])*`?|\[[^\]]*\]?|[\p{L}\p{M}\p{N}_$]+|\S/gu;
  const tokens = [];
  let prefix = '', start = caret, end = caret;
  const unquote = s => s.startsWith('"') ? s.slice(1, -1).replaceAll('""', '"') :
    s.startsWith('[') ? s.slice(1, -1) : s.startsWith('`') ? s.slice(1, -1).replaceAll('``', '`') : s;
  for (const match of sql.matchAll(pattern)) {
    const token = match[0], i = match.index, after = i + token.length;
    const at = caret > i && caret <= after;
    if (/^(--|\/\*|')/.test(token)) {
      if (at) return null;
      if (!token.startsWith("'")) continue;
    }
    if (at && /^[\p{L}\p{M}_$"`\[]/u.test(token)) {
      const quoted = /^["`\[]/.test(token);
      if (quoted && caret === after && token.length > 1 && token.endsWith(token[0] === '[' ? ']' : token[0])) return null;
      start = i;
      end = after;
      prefix = sql.slice(i + (quoted ? 1 : 0), caret).replaceAll('""', '"').toLowerCase();
    }
    tokens.push({raw: token, name: unquote(token), pos: i});
  }
  const before = tokens.filter(token => token.pos < start);
  const previous = before.at(-1)?.raw.toUpperCase();
  const qualifier = previous === '.' ? before.at(-2)?.name.toLowerCase() : null;
  const tablesOnly = previous === 'FROM' || previous === 'JOIN' || qualifier === 'main';
  if (!prefix && !manual && !qualifier && !tablesOnly) return null;
  const catalog = new Map(objects.map(o => [o.name.toLowerCase(), o]));
  const sources = new Map();
  const aliases = new Map();
  for (let i = 0; i < tokens.length - 1; i++) {
    if (!/^(FROM|JOIN)$/i.test(tokens[i].raw)) continue;
    let k = i + 1;
    if (tokens[k + 1]?.raw === '.') k += 2;
    const object = catalog.get(tokens[k]?.name.toLowerCase());
    if (!object) continue;
    sources.set(object.name.toLowerCase(), object);
    const alias = tokens[k + (/^AS$/i.test(tokens[k + 1]?.raw) ? 2 : 1)];
    if (alias && !/^(WHERE|JOIN|LEFT|INNER|RIGHT|FULL|CROSS|NATURAL|ON|GROUP|ORDER|LIMIT|HAVING|UNION|USING)$/i.test(alias.raw))
      aliases.set(alias.name.toLowerCase(), object);
  }
  let tables = [...sources.values()];
  if (qualifier) tables = [aliases.get(qualifier) || catalog.get(qualifier)].filter(Boolean);
  else if (!tables.length && selected) tables = [selected];
  return {start, end, prefix, tables: tablesOnly ? [] : tables, tablesOnly, qualifier, previous};
}

function setupCompletion(editor, list, {context, request, icon}) {
  const keywords = [
    'SELECT', 'FROM', 'WHERE', 'ORDER BY', 'GROUP BY', 'LIMIT', 'OFFSET', 'AND', 'OR', 'AS',
    'DISTINCT', 'JOIN', 'LEFT JOIN', 'INNER JOIN', 'CROSS JOIN', 'ON', 'USING', 'HAVING',
    'ASC', 'DESC', 'LIKE', 'IN', 'BETWEEN', 'IS NULL', 'IS NOT NULL', 'NOT', 'EXISTS',
    'WITH', 'RECURSIVE', 'UNION', 'UNION ALL', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END', 'COLLATE NOCASE'
  ];
  const functions = ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'ROUND', 'ABS', 'LENGTH', 'SUBSTR',
    'TRIM', 'REPLACE', 'UPPER', 'LOWER', 'COALESCE', 'IFNULL', 'DATE', 'DATETIME', 'STRFTIME',
    'GROUP_CONCAT', 'HEX', 'TYPEOF'];
  const columns = new Map();
  let timer, loading, options = [], active = 0, range, composing = false;
  const mirror = document.createElement('div');
  mirror.className = 'sql-mirror';
  mirror.setAttribute('aria-hidden', 'true');
  editor.after(mirror);

  function hide() {
    clearTimeout(timer);
    list.hidden = true;
    list.replaceChildren();
    editor.removeAttribute('aria-activedescendant');
    range = null;
  }

  function position() {
    // A hidden copy preserves textarea wrapping, including CJK and proportional fallback fonts.
    mirror.style.width = editor.clientWidth + 'px';
    mirror.textContent = editor.value.slice(0, editor.selectionStart);
    const marker = document.createElement('span');
    marker.textContent = '\u200b';
    mirror.append(marker);
    const box = editor.getBoundingClientRect();
    const x = box.left + marker.offsetLeft - editor.scrollLeft;
    const y = box.top + marker.offsetTop - editor.scrollTop + 25;
    list.style.left = Math.max(6, Math.min(x, innerWidth - list.offsetWidth - 8)) + 'px';
    list.style.top = Math.max(6, Math.min(y, innerHeight - list.offsetHeight - 8)) + 'px';
  }

  function highlight(i) {
    const entries = list.children;
    entries[active]?.setAttribute('aria-selected', 'false');
    active = (i + options.length) % options.length;
    entries[active].setAttribute('aria-selected', 'true');
    entries[active].scrollIntoView({block: 'nearest'});
    editor.setAttribute('aria-activedescendant', entries[active].id);
  }

  function insert(index) {
    if (!range || editor.selectionStart !== range.caret || editor.value !== range.sql) return hide();
    const item = options[index];
    let value = item.name;
    if (item.identifier) {
      // Always quote identifiers so reserved words, spaces and quotes are unambiguous.
      value = '"' + value.replaceAll('"', '""') + '"';
    }
    const parens = item.kind === '函数' && editor.value[range.end] !== '(';
    if (parens) value += '()';
    if (editor.value.length - (range.end - range.start) + value.length > editor.maxLength) return hide();
    editor.setRangeText(value, range.start, range.end, 'end');
    if (parens) editor.selectionEnd = editor.selectionStart = editor.selectionStart - 1;
    hide();
    editor.dispatchEvent(new InputEvent('input', {inputType: 'insertReplacementText', bubbles: true}));
  }

  function update(manual = false, preserve = false) {
    const {objects, selected, busy} = context();
    if (document.activeElement !== editor || composing || editor.selectionStart !== editor.selectionEnd) return hide();
    const caret = editor.selectionStart, sql = editor.value;
    const info = completionContext(sql, caret, objects, selected, manual);
    if (!info) return hide();
    const {prefix, tables, tablesOnly, qualifier, previous} = info;
    const chosen = preserve && !list.hidden ? options[active]?.name : null;
    range = {...info, caret, sql, manual};
    const matches = [];
    const add = (name, kind, glyph, detail, identifier = false) => {
      const lower = name.toLowerCase();
      if (prefix && !lower.includes(prefix)) return;
      matches.push({name, kind, glyph, detail, identifier, rank: lower.startsWith(prefix) ? 0 : 1});
    };
    const missing = tables.find(t => !columns.has(t.name));
    if (missing && !loading && !busy) loading = {id: request(missing.name), name: missing.name};
    if (!tablesOnly && !qualifier && (!previous || previous === ';')) {
      for (const word of ['SELECT', 'WITH']) add(word, '关键字', 'terminal');
    } else {
      for (const table of tables) {
        for (const column of columns.get(table.name) || []) {
          add(column.name, '字段', column.primaryKey ? 'key' : 'columns', table.name, true);
        }
      }
      if (!tablesOnly && !qualifier) {
        for (const word of keywords) add(word, '关键字', 'terminal');
        for (const fn of functions) add(fn, '函数', 'terminal');
      }
      if (tablesOnly || !qualifier) {
        for (const object of objects) {
          const view = object.type === 'view';
          add(object.name, view ? '视图' : '表', view ? 'view' : 'grid', null, true);
        }
      }
    }
    matches.sort((a, b) => a.rank - b.rank);
    options = matches.slice(0, 60);
    if (!options.length || (!manual && options.length === 1 && !options[0].identifier &&
        options[0].kind === '关键字' && options[0].name.toLowerCase() === prefix)) {
      list.hidden = true;
      editor.removeAttribute('aria-activedescendant');
      return;
    }
    list.replaceChildren();
    options.forEach((item, index) => {
      const row = document.createElement('div');
      row.setAttribute('role', 'option');
      row.id = 'suggestion-' + index;
      const name = document.createElement('span');
      name.textContent = item.name;
      const detail = document.createElement('small');
      detail.textContent = item.detail || item.kind;
      row.title = item.name + ' · ' + detail.textContent;
      row.append(icon(item.glyph), name, detail);
      row.onmousedown = event => event.preventDefault();
      row.onclick = () => insert(index);
      list.append(row);
    });
    list.hidden = false;
    list.scrollTop = 0;
    position();
    highlight(Math.max(0, options.findIndex(item => item.name === chosen)));
  }

  editor.addEventListener('compositionstart', () => { composing = true; hide(); });
  editor.addEventListener('compositionend', () => { composing = false; schedule(); });
  function schedule() {
    hide();
    if (!composing) timer = setTimeout(() => update(), 95);
  }
  editor.addEventListener('input', e => {
    if (!e.isComposing && e.inputType !== 'insertReplacementText') schedule();
  });
  editor.addEventListener('keydown', e => {
    if (e.isComposing || composing) return;
    if (e.ctrlKey && e.code === 'Space') {
      e.preventDefault();
      clearTimeout(timer);
      update(true);
      return;
    }
    if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return hide();
    if (e.key === 'Escape' && !list.hidden) e.preventDefault();
    if (['Escape', 'ArrowLeft', 'ArrowRight', 'Home', 'End', 'PageUp', 'PageDown'].includes(e.key)) return hide();
    if (list.hidden) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      highlight(active + (e.key === 'ArrowDown' ? 1 : -1));
    } else if (e.key === 'Tab' || e.key === 'Enter') {
      e.preventDefault();
      insert(active);
    }
  });
  editor.addEventListener('blur', hide);
  editor.addEventListener('click', hide);
  editor.addEventListener('scroll', hide);
  window.addEventListener('resize', hide);
  return {
    remember: (name, fields) => columns.set(name, fields),
    reset(refresh) {
      hide();
      loading = null;
      if (refresh) columns.clear();
    },
    receive(message) {
      if (!loading || message.id !== loading.id) return false;
      columns.set(loading.name, message.data?.columns || []);
      loading = null;
      if (range && range.sql === editor.value && range.caret === editor.selectionStart) update(range.manual, true);
      return true;
    }
  };
}
