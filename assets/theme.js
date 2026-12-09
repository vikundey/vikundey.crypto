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
  function init() {
    let nav = document.querySelector('.site-nav .site-links, .topbar .nav, .topbar nav, .site-nav, .topbar');
    if (isCpiAccess) nav = document.querySelector('.site-nav .nav-links') || nav;
    if (!nav && (isArticle || isCpiResearch || isNfpResearch)) {
      nav = document.querySelector('header:not(.hero) > .nav, .wrap > nav, nav:has(.brand)');
      if (!nav) {
        nav = document.createElement('div');
        nav.className = 'vk-article-toolbar';
        const host = document.querySelector('.wrap, .shell, .page, main') || document.body;
        host.prepend(nav);
      }
    }
    if (!nav || document.querySelector('.vk-theme-toggle')) return;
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
    const profile = nav.querySelector(isCpiAccess || isCpiResearch || isNfpResearch ? '.profile-link, a[aria-label="Мій профіль"]' : '.profile-link');
    if (profile && profile.parentNode === nav) nav.insertBefore(button, profile); else nav.appendChild(button);
    render();
    window.addEventListener('storage', function (e) {
      if (e.key === key || e.key === null) { theme = e.newValue === 'light' ? 'light' : 'dark'; render(); }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true}); else init();
})();
