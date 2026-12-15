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

  /* Mobile navigation drawer */
  const mobileQuery = window.matchMedia('(max-width: 1024px)');
  const menuButton = document.getElementById('menu-toggle');
  const sidebar = document.getElementById('sidebar');
  const backdrop = document.getElementById('sidebar-backdrop');
  const closeButton = document.getElementById('sidebar-close');
  let navOpen = false;

  function setInert() {
    if (!sidebar) return;
    const mobile = mobileQuery.matches;
    sidebar.inert = mobile && !navOpen;
    const main = document.getElementById('main');
    const footer = document.querySelector('.site-footer');
    if (main) main.inert = mobile && navOpen;
    if (footer) footer.inert = mobile && navOpen;
  }

  function openNav() {
    if (!sidebar || !menuButton) return;
    navOpen = true;
    document.body.classList.add('nav-open');
    menuButton.setAttribute('aria-expanded', 'true');
    setInert();
    if (closeButton) closeButton.focus();
    else {
      const first = sidebar.querySelector('a, button');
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
    if (!navOpen || event.key !== 'Tab' || !sidebar) return;
    const focusable = Array.prototype.slice.call(sidebar.querySelectorAll('a[href], button:not([disabled])'))
      .filter(function (el) { return el.getClientRects().length > 0; });
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (!sidebar.contains(document.activeElement)) {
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

  if (menuButton && sidebar) {
    menuButton.addEventListener('click', function () { navOpen ? closeNav(true) : openNav(); });
    if (closeButton) closeButton.addEventListener('click', function () { closeNav(true); });
    if (backdrop) backdrop.addEventListener('click', function () { closeNav(true); });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && navOpen) { closeNav(true); }
      trapNavFocus(event);
    });
    sidebar.addEventListener('click', function (event) {
      if (navOpen && event.target.closest('a')) closeNav(false);
    });
    const onMobileChange = function () { if (!mobileQuery.matches) closeNav(false); setInert(); };
    if (typeof mobileQuery.addEventListener === 'function') mobileQuery.addEventListener('change', onMobileChange);
    else if (typeof mobileQuery.addListener === 'function') mobileQuery.addListener(onMobileChange);
    setInert();
  }

  /* Copy buttons for fenced code blocks */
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

  /* Table of contents scroll spy */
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
})();
