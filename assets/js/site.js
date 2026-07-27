// Theme toggle and mobile navigation. No dependencies, no build step.
(function () {
  'use strict';

  var root = document.documentElement;

  // ---- Theme ---------------------------------------------------------------

  function currentTheme() {
    var explicit = root.getAttribute('data-theme');
    if (explicit) return explicit;
    return window.matchMedia('(prefers-color-scheme: dark)').matches
      ? 'dark'
      : 'light';
  }

  var toggle = document.querySelector('.theme-toggle');
  if (toggle) {
    toggle.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try {
        localStorage.setItem('theme', next);
      } catch (e) { /* private mode: the choice just won't persist */ }
      toggle.setAttribute(
        'aria-label',
        next === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'
      );
    });
  }

  // ---- Mobile navigation ---------------------------------------------------

  var navToggle = document.querySelector('.nav-toggle');
  var navList = document.getElementById('site-nav-list');
  if (!navToggle || !navList) return;

  var mobile = window.matchMedia('(max-width: 46rem)');

  function setOpen(open) {
    navList.hidden = !open;
    navToggle.setAttribute('aria-expanded', String(open));
    navToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }

  // The list must stay visible (and not `hidden`) on wide viewports.
  function sync() {
    if (mobile.matches) {
      setOpen(false);
    } else {
      navList.hidden = false;
      navToggle.setAttribute('aria-expanded', 'false');
    }
  }

  sync();
  mobile.addEventListener('change', sync);

  navToggle.addEventListener('click', function () {
    setOpen(navList.hidden);
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && mobile.matches && !navList.hidden) {
      setOpen(false);
      navToggle.focus();
    }
  });

  document.addEventListener('click', function (event) {
    if (!mobile.matches || navList.hidden) return;
    if (navList.contains(event.target) || navToggle.contains(event.target)) return;
    setOpen(false);
  });
})();
