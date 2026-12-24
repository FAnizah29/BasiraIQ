const arabic = document.documentElement.lang === 'ar';
const local = (en, ar) => arabic ? ar : en;
document.querySelector('#language').onclick = () => {
  document.cookie = 'language=' + local('ar','en') + '; Max-Age=31536000; Path=/; SameSite=Lax';
  location.reload();
};
const theme = document.querySelector('#theme');
theme.setAttribute('aria-pressed', document.documentElement.dataset.theme === 'dark');
theme.onclick = () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  theme.setAttribute('aria-pressed', root.dataset.theme === 'dark');
  try {localStorage.setItem('basira-theme', root.dataset.theme);} catch {}
};
function linkDistrict(id, name) {
  const link = document.getElementById(id);
  const url = new URL(link.href);
  url.searchParams.set('district', name);
  link.href = url.href;
}
function showDialog(id) {
  document.querySelector('dialog[open]')?.close();
  document.getElementById(id).showModal();
}
document.querySelectorAll('[data-open]').forEach(button => {
  button.onclick = () => showDialog(button.dataset.open);
});
document.querySelectorAll('[data-close]').forEach(button => {
  button.onclick = () => button.closest('dialog').close();
});

