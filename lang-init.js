'use strict';
(() => {
  const root = document.documentElement;
  let lang = 'zh';
  try {
    if (localStorage.getItem('collection-room-lang') === 'en') lang = 'en';
  } catch {}
  root.lang = lang === 'en' ? 'en' : 'zh-CN';
  root.dataset.lang = lang;
  if (lang === 'en') {
    root.classList.add('i18n-pending');
    setTimeout(() => root.classList.remove('i18n-pending'), 2000);
  }
})();
