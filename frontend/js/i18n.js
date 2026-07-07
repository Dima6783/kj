const SUPPORTED_LANGS = ["ru", "tr", "uk"];

async function fetchLocale(lang) {
  const cached = localStorage.getItem(`i18n_${lang}`);
  if (cached) return JSON.parse(cached);
  const res = await fetch(`/locales/${lang}.json`);
  const dict = await res.json();
  localStorage.setItem(`i18n_${lang}`, JSON.stringify(dict));
  return dict;
}

function detectInitialLang() {
  const stored = localStorage.getItem("lang");
  if (stored && SUPPORTED_LANGS.includes(stored)) return stored;
  const browserLang = (navigator.language || "tr").slice(0, 2);
  return SUPPORTED_LANGS.includes(browserLang) ? browserLang : "tr";
}

function applyTranslations(dict) {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (dict[key]) el.textContent = dict[key];
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.dataset.i18nPlaceholder;
    if (dict[key]) el.placeholder = dict[key];
  });
  document.querySelectorAll(".lang-switch button").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === window.currentLang);
  });
}

async function setLang(lang) {
  if (!SUPPORTED_LANGS.includes(lang)) lang = "tr";
  window.currentLang = lang;
  localStorage.setItem("lang", lang);
  const dict = await fetchLocale(lang);
  window.currentDict = dict;
  applyTranslations(dict);
  document.dispatchEvent(new CustomEvent("langchange", { detail: { lang, dict } }));

  // persist to profile if logged in
  const token = localStorage.getItem("token");
  if (token) {
    fetch("/api/auth/me/lang", {
      method: "PATCH",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ preferred_lang: lang }),
    }).catch(() => {});
  }
}

function t(key) {
  return (window.currentDict && window.currentDict[key]) || key;
}

async function initI18n() {
  const lang = detectInitialLang();
  await setLang(lang);
  document.querySelectorAll(".lang-switch button").forEach((btn) => {
    btn.addEventListener("click", () => setLang(btn.dataset.lang));
  });
}
