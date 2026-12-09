/* Synchronous head script prevents a flash of the default theme. */
(function () {
  'use strict';
  const key = 'vikundey-theme';
  const root = document.documentElement;
  const pathParts = location.pathname.split('/').filter(Boolean).filter(part => part !== 'index.html');
  const isArticle = pathParts[0] === 'thoughts' && pathParts.length >= 3;
  if (isArticle) root.dataset.vkPage = 'thoughts-article';
  const isCpiAccess = pathParts[0] === 'cpi' && pathParts.length === 2 && pathParts[1] === 'access';
  const isCpiResearch = pathParts[0] === 'cpi' && /^\d{4}-\d{2}-\d{2}$/.test(pathParts[1] || '') && pathParts.length === 2;
  if (isCpiAccess) root.dataset.vkPage = 'cpi-access';
  if (isCpiResearch) root.dataset.vkPage = 'cpi-research';
  const isNfpResearch = pathParts[0] === 'nfp' && pathParts.length === 2 && /^\d{4}-\d{2}-\d{2}$/.test(pathParts[1] || '');
  if (isNfpResearch) root.dataset.vkPage = 'nfp-research';
  if (isArticle || isCpiResearch || isNfpResearch) root.dataset.vkPublication = 'true';
  let theme = 'dark';
  try { if (localStorage.getItem(key) === 'light') theme = 'light'; } catch (_) {}
  root.dataset.vkTheme = theme;
  const icons = {
    dark: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></svg>',
    light: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 14.2A9 9 0 0 1 9.8 3.2a9 9 0 1 0 11 11Z"/></svg>'
  };
  // Keep original links and their IDs/classes/listeners; only group layout.
  function isProfile(el) {
    if (el.matches('.profile-link, [aria-label="Мій профіль"], [aria-label="Профіль"]')) return true;
    if (!el.matches('a[href]')) return false;
    if (/^\/profile(?:\/|$|[?#])/.test(el.getAttribute('href') || '')) return true;
    try { const u = new URL(el.href, location.href); return u.origin === location.origin && /^\/profile(?:\/|$)/.test(u.pathname); } catch (_) { return false; }
  }
  function layoutNavbar(bar, nav) {
    if (!bar || !nav || bar.classList.contains('vk-navbar-layout') || !CSS.supports('grid-template-columns', 'subgrid')) return;
    const brand = Array.from(bar.children).find(el => el.matches('.brand,.site-brand'));
    if (!brand) return;
    // Unknown header structures keep their native layout rather than lose controls.
    if (nav !== bar && (nav.parentElement !== bar || Array.from(bar.children).some(el => el !== brand && el !== nav))) return;
    const children = Array.from(nav.children).filter(el => el !== brand);
    if (!children.some(el => el.matches('a[href]') && !isProfile(el))) return;
    if (children.some(el => !el.matches('a,button,.vk-theme-toggle'))) return;
    const menu = document.createElement('div');
    const actions = document.createElement('div');
    menu.className = 'vk-navbar-menu'; actions.className = 'vk-navbar-actions';
    children.forEach(el => (isProfile(el) || el.matches('button,.vk-theme-toggle') ? actions : menu).appendChild(el));
    // Theme control first, profile last; preserve the actual link nodes.
    const toggle = actions.querySelector('.vk-theme-toggle');
    if (toggle) actions.prepend(toggle);
    nav.append(menu, actions);
    brand.classList.add('vk-navbar-brand');
    if (nav !== bar) nav.classList.add('vk-navbar-links');
    bar.classList.add('vk-navbar-layout','vk-navbar-compact');
    function fit() {
      const style = getComputedStyle(bar);
      const available = bar.clientWidth - parseFloat(style.paddingLeft || 0) - parseFloat(style.paddingRight || 0);
      const gap = parseFloat(style.columnGap) || 12;
      // Measure intrinsic widths even when the menu is wrapped in compact mode.
      const width = el => Array.from(el.children).filter(x => x.getClientRects().length).reduce((sum,x) => { const s = getComputedStyle(x); return sum + x.getBoundingClientRect().width + (parseFloat(s.marginLeft)||0) + (parseFloat(s.marginRight)||0); }, 0) + Math.max(0, Array.from(el.children).filter(x=>x.getClientRects().length).length-1)*7;
      const brandWidth = Math.max(brand.scrollWidth, brand.getBoundingClientRect().width);
      const required = width(menu) + 2 * Math.max(brandWidth, width(actions)) + 2 * gap + 4;
      bar.classList.toggle('vk-navbar-compact', available < required);
    }
    fit();
    if (typeof ResizeObserver !== 'undefined') {
      const observer = new ResizeObserver(fit);
      [bar, brand, menu, actions].forEach(el => observer.observe(el));
    }
    window.addEventListener('resize', fit, {passive:true});
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  }
  function init() {
    let bar = document.querySelector('.site-nav, .topbar');
    let nav = bar ? (bar.querySelector(':scope > .site-links, :scope > .nav-links, :scope > .nav, :scope > nav') || bar) : null;
    if (!nav && (isArticle || isCpiResearch || isNfpResearch)) {
      nav = document.querySelector('header:not(.hero) > .nav, .wrap > nav, nav:has(.brand)');
      if (!nav) {
        nav = document.createElement('div');
        nav.className = 'vk-article-toolbar';
        const host = document.querySelector('.wrap, .shell, .page, main') || document.body;
        host.prepend(nav);
      }
    }
    if (!nav) return;
    if (!bar && nav.matches('nav') && nav.querySelector(':scope > .brand, :scope > .site-brand')) bar = nav;
    if (document.querySelector('.vk-theme-toggle')) { layoutNavbar(bar, nav); return; }
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'vk-theme-toggle';
    function render() {
      root.dataset.vkTheme = theme;
      button.innerHTML = icons[theme];
      const label = theme === 'dark' ? 'Увімкнути світлу тему' : 'Увімкнути темну тему';
      button.setAttribute('aria-label', label); button.title = label;
    }
    button.addEventListener('click', function () {
      theme = theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, theme); } catch (_) {}
      render();
    });
    const profile = Array.from(nav.children).find(isProfile);
    if (profile && profile.parentNode === nav) nav.insertBefore(button, profile); else nav.appendChild(button);
    render();
    layoutNavbar(bar, nav);
    window.addEventListener('storage', function (e) {
      if (e.key === key || e.key === null) { theme = e.newValue === 'light' ? 'light' : 'dark'; render(); }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true}); else init();
})();
