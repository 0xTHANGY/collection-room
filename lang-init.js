'use strict';
const languageTags = { ja: 'ja', en: 'en', ko: 'ko', 'zh-Hans': 'zh-CN', 'zh-Hant': 'zh-TW' };

(() => {
  function resolveLanguage(tag) {
    const code = tag?.trim().toLowerCase() || '';
    const primary = code.match(/^(ja|en|ko)(?:-[a-z0-9]{1,8})*$/);
    if (primary) return primary[1];
    if (/^zh-hans(?:-[a-z0-9]{1,8})*$/.test(code)) return 'zh-Hans';
    if (/^zh-hant(?:-[a-z0-9]{1,8})*$/.test(code)) return 'zh-Hant';
    if (/^zh(?:-(?:tw|hk|mo))$/.test(code)) return 'zh-Hant';
    if (/^zh(?:-(?:cn|sg))?$/.test(code)) return 'zh-Hans';
    return null;
  }

  const root = document.documentElement;
  let lang = resolveLanguage(new URLSearchParams(location.search).get('lang'));
  try {
    lang ||= resolveLanguage(localStorage.getItem('collection-room-lang'));
  } catch {}
  lang ||= [...(navigator.languages || []), navigator.language].map(resolveLanguage).find(Boolean) || 'en';
  root.lang = languageTags[lang];
  root.dataset.lang = lang;
  if (lang !== 'zh-Hans') root.classList.add('i18n-pending');
})();
