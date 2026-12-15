'use strict';

(function () {
  const root = document.documentElement;
  const isZh = (root.lang || '').toLowerCase().startsWith('zh');
  const THEME_KEY = 'ql-site-theme';
  const themeModes = ['auto', 'light', 'dark'];
  const themeIcons = {
    auto: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>',
    light: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42M17.65 17.65l1.42 1.42M2 12h2M20 12h2M4.93 19.07l1.42-1.42M17.65 6.35l1.42-1.42"/></svg>',
    dark: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10Z"/></svg>'
  };
  const themeLabels = isZh
    ? { auto: '主题：跟随系统，点击切换为浅色', light: '主题：浅色，点击切换为深色', dark: '主题：深色，点击切换为跟随系统' }
    : { auto: 'Theme: system, click for light', light: 'Theme: light, click for dark', dark: 'Theme: dark, click for system' };

  function readTheme() {
    try {
      const saved = localStorage.getItem(THEME_KEY);
      if (themeModes.includes(saved)) return saved;
    } catch (e) { /* storage may be unavailable */ }
    return root.dataset.themeMode && themeModes.includes(root.dataset.themeMode) ? root.dataset.themeMode : 'auto';
  }

  function applyTheme(mode) {
    const resolved = mode === 'dark' || (mode === 'auto' && window.matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light';
    root.dataset.theme = resolved;
    root.dataset.themeMode = mode;
    const button = document.getElementById('theme-toggle');
    if (button) {
      button.innerHTML = themeIcons[mode];
      button.setAttribute('aria-label', themeLabels[mode]);
      button.setAttribute('title', themeLabels[mode]);
    }
  }

  let themeMode = readTheme();
  applyTheme(themeMode);
  const themeButton = document.getElementById('theme-toggle');
  if (themeButton) {
    themeButton.addEventListener('click', function () {
      themeMode = themeModes[(themeModes.indexOf(themeMode) + 1) % themeModes.length];
      applyTheme(themeMode);
      try { localStorage.setItem(THEME_KEY, themeMode); } catch (e) { /* ignore */ }
    });
  }
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  const onSchemeChange = function () { if (themeMode === 'auto') applyTheme('auto'); };
  if (typeof media.addEventListener === 'function') media.addEventListener('change', onSchemeChange);
  else if (typeof media.addListener === 'function') media.addListener(onSchemeChange);

  /* ------------------------------------------------------------------
   * Mobile navigation (docs sidebar drawer or landing dropdown)
   * ------------------------------------------------------------------ */
  const mobileQuery = window.matchMedia('(max-width: 1024px)');
  const menuButton = document.getElementById('menu-toggle');
  const sidebar = document.getElementById('sidebar');
  const landingNav = document.getElementById('landing-mobile-nav');
  const panel = sidebar || landingNav;
  const backdrop = document.getElementById('sidebar-backdrop') || document.getElementById('landing-mobile-backdrop');
  const closeButton = document.getElementById('sidebar-close');
  let navOpen = false;

  function setInert() {
    if (!panel) return;
    const mobile = mobileQuery.matches;
    if (sidebar) {
      sidebar.inert = mobile && !navOpen;
      const main = document.getElementById('main');
      const footer = document.querySelector('.site-footer');
      if (main) main.inert = mobile && navOpen;
      if (footer) footer.inert = mobile && navOpen;
    } else {
      landingNav.inert = !navOpen;
      const main = document.getElementById('main');
      const footer = document.querySelector('.site-footer');
      if (main) main.inert = navOpen;
      if (footer) footer.inert = navOpen;
    }
  }

  function openNav() {
    if (!panel || !menuButton) return;
    navOpen = true;
    document.body.classList.add('nav-open');
    menuButton.setAttribute('aria-expanded', 'true');
    setInert();
    if (closeButton) closeButton.focus();
    else {
      const first = panel.querySelector('button, a');
      if (first) first.focus();
    }
  }

  function closeNav(returnFocus) {
    if (!navOpen) return;
    navOpen = false;
    document.body.classList.remove('nav-open');
    if (menuButton) menuButton.setAttribute('aria-expanded', 'false');
    setInert();
    if (returnFocus && menuButton) menuButton.focus();
  }

  function trapNavFocus(event) {
    if (!navOpen || event.key !== 'Tab' || !panel) return;
    const focusable = Array.prototype.slice.call(panel.querySelectorAll('a[href], button:not([disabled])'))
      .filter(function (el) { return el.getClientRects().length > 0; });
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (!panel.contains(document.activeElement)) {
      event.preventDefault();
      first.focus();
    } else if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  if (menuButton && panel) {
    menuButton.addEventListener('click', function () { navOpen ? closeNav(true) : openNav(); });
    if (closeButton) closeButton.addEventListener('click', function () { closeNav(true); });
    if (backdrop) backdrop.addEventListener('click', function () { closeNav(true); });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && navOpen) { closeNav(true); }
      trapNavFocus(event);
    });
    panel.addEventListener('click', function (event) {
      if (navOpen && event.target.closest('a')) closeNav(false);
    });
    const onMobileChange = function () { if (!mobileQuery.matches) closeNav(false); setInert(); };
    if (typeof mobileQuery.addEventListener === 'function') mobileQuery.addEventListener('change', onMobileChange);
    else if (typeof mobileQuery.addListener === 'function') mobileQuery.addListener(onMobileChange);
    setInert();
  }

  /* ------------------------------------------------------------------
   * Copy buttons for fenced code blocks
   * ------------------------------------------------------------------ */
  const copyLabels = isZh
    ? { idle: '复制', copied: '已复制', failed: '复制失败', aria: '复制代码' }
    : { idle: 'Copy', copied: 'Copied', failed: 'Copy failed', aria: 'Copy code' };
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallbackCopy(text); });
    }
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    try {
      const area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      const ok = document.execCommand('copy');
      area.remove();
      return ok;
    } catch (e) { return false; }
  }
  document.querySelectorAll('.prose pre').forEach(function (pre) {
    if (pre.querySelector('.copy-btn')) return;
    if (!pre.hasAttribute('tabindex')) pre.setAttribute('tabindex', '0');
    const code = pre.querySelector('code') || pre;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy-btn';
    button.textContent = copyLabels.idle;
    button.setAttribute('aria-label', copyLabels.aria);
    let timer = null;
    button.addEventListener('click', function () {
      copyText(code.innerText).then(function (ok) {
        button.textContent = ok ? copyLabels.copied : copyLabels.failed;
        button.classList.toggle('copied', ok);
        clearTimeout(timer);
        timer = setTimeout(function () {
          button.textContent = copyLabels.idle;
          button.classList.remove('copied');
        }, 1600);
      });
    });
    pre.appendChild(button);
  });

  /* ------------------------------------------------------------------
   * Table of contents scroll spy
   * ------------------------------------------------------------------ */
  const tocLinks = Array.prototype.slice.call(document.querySelectorAll('.toc a[href^="#"]'));
  if (tocLinks.length) {
    const entries = tocLinks.map(function (link) {
      const id = decodeURIComponent(link.getAttribute('href').slice(1));
      return { link: link, heading: document.getElementById(id) };
    }).filter(function (entry) { return entry.heading; });
    let ticking = false;
    function updateToc() {
      ticking = false;
      if (!entries.length) return;
      let active = null;
      for (const entry of entries) {
        if (entry.heading.getBoundingClientRect().top <= 120) active = entry;
        else break;
      }
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) active = entries[entries.length - 1];
      entries.forEach(function (entry) {
        const on = entry === active;
        entry.link.classList.toggle('active', on);
        if (on) entry.link.setAttribute('aria-current', 'location');
        else entry.link.removeAttribute('aria-current');
      });
    }
    function requestUpdate() {
      if (!ticking) { ticking = true; window.requestAnimationFrame(updateToc); }
    }
    window.addEventListener('scroll', requestUpdate, { passive: true });
    window.addEventListener('resize', requestUpdate);
    updateToc();
  }

  /* ------------------------------------------------------------------
   * Reading progress + back to top
   * ------------------------------------------------------------------ */
  const progressBar = document.getElementById('reading-progress');
  const backToTop = document.getElementById('back-to-top');
  if (progressBar || backToTop) {
    let ticking = false;
    function updateScrollUi() {
      ticking = false;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      if (progressBar) {
        const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
        progressBar.style.transform = 'scaleX(' + ratio.toFixed(4) + ')';
      }
      if (backToTop) backToTop.classList.toggle('visible', window.scrollY > 520);
    }
    function requestScrollUi() {
      if (!ticking) { ticking = true; window.requestAnimationFrame(updateScrollUi); }
    }
    window.addEventListener('scroll', requestScrollUi, { passive: true });
    window.addEventListener('resize', requestScrollUi);
    updateScrollUi();
    if (backToTop) {
      backToTop.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    }
  }

  /* ------------------------------------------------------------------
   * Screenshot showcase + lightbox
   * ------------------------------------------------------------------ */
  const thumbs = Array.prototype.slice.call(document.querySelectorAll('.showcase-thumbs .thumb'));
  const showcaseImage = document.getElementById('showcase-image');
  const showcaseTitle = document.getElementById('showcase-title');
  const showcaseDesc = document.getElementById('showcase-desc');
  const showcaseIndex = document.getElementById('showcase-index');
  const showcaseOpen = document.getElementById('showcase-open');
  let galleryIndex = 0;
  let lightbox = null;
  let lightboxReturnFocus = null;

  function openLightbox() {
    if (!showcaseImage) return;
    if (!lightbox) {
      lightbox = document.createElement('div');
      lightbox.className = 'lightbox';
      lightbox.hidden = true;
      lightbox.innerHTML = '<button class="lightbox-close" type="button" aria-label="关闭大图"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M6 18 18 6"/></svg></button><img alt=""><div class="lightbox-caption"></div>';
      document.body.appendChild(lightbox);
      lightbox.addEventListener('click', function (event) {
        if (event.target === lightbox || event.target.closest('.lightbox-close')) closeLightbox();
      });
      lightbox.querySelector('.lightbox-close').setAttribute('aria-label', isZh ? '关闭大图' : 'Close image');
    }
    const img = lightbox.querySelector('img');
    img.src = showcaseImage.currentSrc || showcaseImage.src;
    img.alt = showcaseImage.alt || '';
    lightbox.querySelector('.lightbox-caption').textContent = (showcaseTitle ? showcaseTitle.textContent : '') + (showcaseDesc ? ' · ' + showcaseDesc.textContent : '');
    lightboxReturnFocus = document.activeElement;
    lightbox.hidden = false;
    document.body.style.overflow = 'hidden';
    lightbox.querySelector('.lightbox-close').focus();
  }

  function closeLightbox() {
    if (!lightbox || lightbox.hidden) return;
    lightbox.hidden = true;
    document.body.style.overflow = '';
    if (lightboxReturnFocus && typeof lightboxReturnFocus.focus === 'function') lightboxReturnFocus.focus();
  }

  function selectGallery(index) {
    if (!thumbs.length) return;
    galleryIndex = (index + thumbs.length) % thumbs.length;
    const active = thumbs[galleryIndex];
    thumbs.forEach(function (thumb, i) {
      const on = i === galleryIndex;
      thumb.setAttribute('aria-selected', on ? 'true' : 'false');
      thumb.tabIndex = on ? 0 : -1;
    });
    if (showcaseImage) {
      showcaseImage.src = active.dataset.src;
      showcaseImage.alt = active.dataset.alt || active.dataset.title || '';
    }
    if (showcaseTitle) showcaseTitle.textContent = active.dataset.title || '';
    if (showcaseDesc) showcaseDesc.textContent = active.dataset.desc || '';
    if (showcaseIndex) showcaseIndex.textContent = String(galleryIndex + 1);
    const stage = document.getElementById('showcase-stage');
    if (stage && active.id) stage.setAttribute('aria-labelledby', active.id);
  }

  thumbs.forEach(function (thumb, index) {
    thumb.addEventListener('click', function () { selectGallery(index); });
    thumb.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowRight' || event.key === 'ArrowDown') { event.preventDefault(); selectGallery(index + 1); thumbs[galleryIndex].focus(); }
      else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') { event.preventDefault(); selectGallery(index - 1); thumbs[galleryIndex].focus(); }
    });
  });
  if (thumbs.length) {
    thumbs.forEach(function (thumb, i) { thumb.tabIndex = i === 0 ? 0 : -1; });
    selectGallery(0);
  }
  if (showcaseOpen) showcaseOpen.addEventListener('click', openLightbox);
  document.addEventListener('keydown', function (event) {
    if (!lightbox || lightbox.hidden) return;
    if (event.key === 'Escape') { event.preventDefault(); closeLightbox(); }
    else if (event.key === 'Tab') {
      event.preventDefault();
      lightbox.querySelector('.lightbox-close').focus();
    }
  });

  /* ------------------------------------------------------------------
   * Search modal (Ctrl/Cmd+K) backed by assets/search-index.json
   * ------------------------------------------------------------------ */
  const searchOverlay = document.getElementById('search-overlay');
  const searchInput = document.getElementById('search-input');
  const searchResults = document.getElementById('search-results');
  const searchClose = document.getElementById('search-close');
  const searchOpeners = Array.prototype.slice.call(document.querySelectorAll('#search-open, [data-search-open]'));
  let searchItems = null;
  let searchPromise = null;
  let searchActive = -1;
  let searchReturnFocus = null;
  const searchLabels = isZh
    ? { quick: '快速入口', empty: '没有找到匹配内容，试试其他关键词', loading: '正在加载搜索索引…', failed: '搜索索引加载失败，请刷新重试', pages: '文档页面' }
    : { quick: 'Quick links', empty: 'No matches. Try another keyword.', loading: 'Loading search index…', failed: 'Could not load the search index. Reload and try again.', pages: 'Documentation pages' };

  function searchBase() {
    const script = document.querySelector('script[src$="/assets/site.js"]');
    const src = script ? script.getAttribute('src') : '';
    return src ? src.replace(/assets\/site\.js(?:\?.*)?$/, '') : '/';
  }

  function loadSearchIndex() {
    if (searchItems) return Promise.resolve(searchItems);
    if (searchPromise) return searchPromise;
    searchPromise = fetch(searchBase() + 'assets/search-index.json', { cache: 'force-cache' })
      .then(function (response) { if (!response.ok) throw new Error('HTTP ' + response.status); return response.json(); })
      .then(function (data) { searchItems = Array.isArray(data.items) ? data.items : []; return searchItems; })
      .catch(function () { searchPromise = null; throw new Error('search index'); });
    return searchPromise;
  }

  function clearNode(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  function appendHighlighted(parent, text, tokens) {
    if (!tokens.length) { parent.appendChild(document.createTextNode(text)); return; }
    const lower = text.toLowerCase();
    const ranges = [];
    tokens.forEach(function (token) {
      if (!token) return;
      let from = 0;
      while (from < lower.length) {
        const at = lower.indexOf(token, from);
        if (at < 0) break;
        ranges.push([at, at + token.length]);
        from = at + token.length;
      }
    });
    ranges.sort(function (a, b) { return a[0] - b[0]; });
    let cursor = 0;
    ranges.forEach(function (range) {
      if (range[0] < cursor) return;
      if (range[0] > cursor) parent.appendChild(document.createTextNode(text.slice(cursor, range[0])));
      const mark = document.createElement('mark');
      mark.textContent = text.slice(range[0], range[1]);
      parent.appendChild(mark);
      cursor = range[1];
    });
    if (cursor < text.length) parent.appendChild(document.createTextNode(text.slice(cursor)));
  }

  function renderQuickLinks() {
    clearNode(searchResults);
    const wrap = document.createElement('div');
    wrap.className = 'search-quick';
    const title = document.createElement('p');
    title.className = 'search-quick-title';
    title.textContent = searchLabels.quick;
    wrap.appendChild(title);
    const seen = {};
    let quickIndex = 0;
    (searchItems || []).forEach(function (item) {
      const baseUrl = item.url.split('#')[0];
      if (seen[baseUrl]) return;
      seen[baseUrl] = true;
      const link = document.createElement('a');
      link.className = 'search-result';
      link.href = baseUrl;
      link.id = 'search-quick-' + quickIndex++;
      link.setAttribute('role', 'option');
      link.setAttribute('aria-selected', 'false');
      link.addEventListener('click', function () { closeSearch(false); });
      const head = document.createElement('span');
      head.className = 'search-result-head';
      const page = document.createElement('span');
      page.className = 'search-result-page';
      page.textContent = item.pageLabel;
      const name = document.createElement('span');
      name.className = 'search-result-title';
      name.textContent = item.title;
      head.appendChild(page);
      head.appendChild(name);
      link.appendChild(head);
      wrap.appendChild(link);
    });
    searchResults.appendChild(wrap);
  }

  function renderSearchResults(query) {
    clearNode(searchResults);
    searchActive = -1;
    const tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
    if (!tokens.length) { renderQuickLinks(); return; }
    const matches = [];
    (searchItems || []).forEach(function (item) {
      const title = (item.title || '').toLowerCase();
      const snippet = (item.snippet || '').toLowerCase();
      const page = (item.pageLabel || '').toLowerCase();
      const haystack = title + ' ' + snippet + ' ' + page;
      if (!tokens.every(function (token) { return haystack.indexOf(token) >= 0; })) return;
      let score = 0;
      tokens.forEach(function (token) {
        if (title === token) score += 12;
        else if (title.indexOf(token) === 0) score += 8;
        else if (title.indexOf(token) >= 0) score += 5;
        if (snippet.indexOf(token) >= 0) score += 2;
        if (page.indexOf(token) >= 0) score += 1;
      });
      matches.push({ item: item, score: score });
    });
    matches.sort(function (a, b) { return b.score - a.score; });
    if (!matches.length) {
      const empty = document.createElement('p');
      empty.className = 'search-empty';
      empty.textContent = searchLabels.empty;
      searchResults.appendChild(empty);
      return;
    }
    matches.slice(0, 14).forEach(function (match, index) {
      const item = match.item;
      const link = document.createElement('a');
      link.className = 'search-result';
      link.href = item.url;
      link.id = 'search-result-' + index;
      link.setAttribute('role', 'option');
      link.setAttribute('aria-selected', 'false');
      const head = document.createElement('span');
      head.className = 'search-result-head';
      const page = document.createElement('span');
      page.className = 'search-result-page';
      page.textContent = item.pageLabel || '';
      const title = document.createElement('span');
      title.className = 'search-result-title';
      appendHighlighted(title, item.title || '', tokens);
      head.appendChild(page);
      head.appendChild(title);
      link.appendChild(head);
      const snippet = document.createElement('span');
      snippet.className = 'search-result-snippet';
      appendHighlighted(snippet, item.snippet || '', tokens);
      link.appendChild(snippet);
      link.addEventListener('click', function () { closeSearch(false); });
      searchResults.appendChild(link);
    });
  }

  function setSearchActive(index) {
    const results = Array.prototype.slice.call(searchResults.querySelectorAll('.search-result[role="option"]'));
    if (!results.length) { searchActive = -1; return; }
    searchActive = (index + results.length) % results.length;
    results.forEach(function (result, i) {
      const on = i === searchActive;
      result.classList.toggle('active', on);
      result.setAttribute('aria-selected', on ? 'true' : 'false');
      if (on) result.scrollIntoView({ block: 'nearest' });
    });
  }

  function openSearch() {
    if (!searchOverlay || !searchInput) return;
    if (navOpen) closeNav(false);
    searchReturnFocus = document.activeElement;
    searchOverlay.hidden = false;
    document.body.style.overflow = 'hidden';
    searchInput.value = '';
    searchInput.focus();
    if (!searchItems) {
      clearNode(searchResults);
      const loading = document.createElement('p');
      loading.className = 'search-empty';
      loading.textContent = searchLabels.loading;
      searchResults.appendChild(loading);
    }
    loadSearchIndex().then(function () {
      if (!searchOverlay.hidden) renderSearchResults(searchInput.value.trim());
    }).catch(function () {
      clearNode(searchResults);
      const failed = document.createElement('p');
      failed.className = 'search-empty';
      failed.textContent = searchLabels.failed;
      searchResults.appendChild(failed);
    });
  }

  function closeSearch(restoreFocus) {
    if (!searchOverlay || searchOverlay.hidden) return;
    searchOverlay.hidden = true;
    document.body.style.overflow = '';
    if (restoreFocus !== false && searchReturnFocus && typeof searchReturnFocus.focus === 'function') searchReturnFocus.focus();
  }

  if (searchOverlay && searchInput && searchResults) {
    searchOpeners.forEach(function (opener) { opener.addEventListener('click', openSearch); });
    if (searchClose) searchClose.addEventListener('click', function () { closeSearch(true); });
    searchOverlay.addEventListener('mousedown', function (event) { if (event.target === searchOverlay) closeSearch(true); });
    let searchTimer = null;
    searchInput.addEventListener('input', function () {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(function () { renderSearchResults(searchInput.value.trim()); }, 80);
    });
    searchInput.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowDown') { event.preventDefault(); setSearchActive(searchActive + 1); }
      else if (event.key === 'ArrowUp') { event.preventDefault(); setSearchActive(searchActive - 1); }
      else if (event.key === 'Enter') {
        const results = Array.prototype.slice.call(searchResults.querySelectorAll('.search-result[role="option"]'));
        const target = results[searchActive] || results[0];
        if (target) { event.preventDefault(); closeSearch(false); window.location.href = target.getAttribute('href'); }
      } else if (event.key === 'Escape') { event.preventDefault(); closeSearch(true); }
    });
    document.addEventListener('keydown', function (event) {
      const key = event.key.toLowerCase();
      if ((event.ctrlKey || event.metaKey) && key === 'k') { event.preventDefault(); openSearch(); return; }
      if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey) {
        const tag = (event.target && event.target.tagName || '').toLowerCase();
        if (tag !== 'input' && tag !== 'textarea' && tag !== 'select' && !(event.target && event.target.isContentEditable)) { event.preventDefault(); openSearch(); }
      }
      if (!searchOverlay.hidden) {
        if (event.key === 'Escape') { event.preventDefault(); closeSearch(true); }
        else if (event.key === 'Tab') {
          const focusable = Array.prototype.slice.call(searchOverlay.querySelectorAll('input, a[href], button:not([disabled])'));
          if (!focusable.length) return;
          const first = focusable[0];
          const last = focusable[focusable.length - 1];
          if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
          else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
          else if (!searchOverlay.contains(document.activeElement)) { event.preventDefault(); first.focus(); }
        }
      }
    });
  }
})();
