const form = document.querySelector('#analysis');
const outcome = document.querySelector('#outcome');
const statusLine = document.querySelector('#state');
const exportLink = document.querySelector('#export');
let period = 'year';
let timer, pending;

function setPeriod(value) {
  period = value;
  document.querySelectorAll('[data-period]').forEach(b => b.setAttribute('aria-pressed', b.dataset.period === value));
  document.querySelectorAll('[data-flow]').forEach(div => div.hidden = div.dataset.flow !== value);
}
function links(params) {
  const query = new URLSearchParams(params);
  exportLink.href = '/analyzer?' + query + '&export=csv';
  for (const key of ['price','rent','target']) query.delete(key);
  for (const a of document.querySelectorAll('nav a, a.brand')) {
    const path = new URL(a.href).pathname;
    const next = new URLSearchParams(path === '/analyzer' ? params : query);
    if (path === '/compare') next.set('first',params.get('district'));
    a.href = path + '?' + next;
  }
}
function refresh() {
  clearTimeout(timer);
  pending?.abort();
  document.querySelector('#months').textContent = form.elements.vacancy.value;
  outcome.classList.add('pending');
  exportLink.removeAttribute('href');
  document.querySelector('.jump bdi').textContent = '';
  if (!form.checkValidity()) {
    statusLine.textContent = local('Check the highlighted inputs. Results paused.','تحقق من الحقول المحددة لتحديث النتائج.');
    return;
  }
  statusLine.textContent = local('Updating…','جارٍ التحديث…');
  timer = setTimeout(async () => {
    const params = new URLSearchParams(new FormData(form));
    const url = '/analyzer?' + params;
    const controller = new AbortController();
    pending = controller;
    try {
      const response = await fetch(url,{headers:{'X-Results':'1'}, signal:controller.signal});
      if (!response.ok) throw new Error();
      const html = await response.text();
      if (controller.signal.aborted) return;
      outcome.innerHTML = html;
      const values = outcome.querySelector('.summary').dataset;
      form.elements.price.placeholder = values.price;
      form.elements.rent.placeholder = values.rent;
      document.querySelector('.jump bdi').textContent = outcome.querySelector('.hero-rate strong').textContent;
      setPeriod(period);
      links(params);
      history.replaceState(null,'',url);
      outcome.classList.remove('pending');
      statusLine.textContent = local('Results updated','تم تحديث النتائج');
    } catch(error) {
      if (error.name !== 'AbortError') statusLine.textContent = local('Could not update. Check inputs and retry.','تعذّر التحديث. تحقق من المدخلات وحاول مجددًا.');
    }
  },160);
}
form.oninput = refresh;
form.onsubmit = event => {event.preventDefault();refresh();};
document.getElementById('estimates').onclick = () => {
  form.elements.price.value = '';
  form.elements.rent.value = '';
  refresh();
};
outcome.onclick = event => {
  const button = event.target.closest('button');
  if (!button) return;
  if (button.dataset.period) setPeriod(button.dataset.period);
  if (button.dataset.month) {
    form.elements.vacancy.value = button.dataset.month;
    refresh();
  }
};
function preview(event) {
  const button = event.target.closest('[data-month]');
  if (button) document.querySelector('#preview').textContent = button.dataset.rate;
}
outcome.onmouseover = outcome.onfocusin = preview;
outcome.onmouseout = outcome.onfocusout = () => {
  document.querySelector('#preview').textContent = outcome.querySelector('[data-month][aria-pressed=true]').dataset.rate;
};
links(new URLSearchParams(new FormData(form)));
