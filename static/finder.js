const criteria = document.getElementById('criteria');
const shortlist = document.getElementById('shortlist');
const feedback = document.getElementById('feedback');
const download = document.getElementById('export');
const fields = criteria.elements;
let pending, timer;

function updateFinder(resetGroup) {
  clearTimeout(timer);
  pending?.abort();
  if (resetGroup) fields.group.value = 'all';
  if (+fields.stress.value < +fields.vacancy.value) fields.stress.value = fields.vacancy.value;
  for (const key of ['stress','vacancy']) document.getElementById(key+'Value').textContent = fields[key].value;
  download.removeAttribute('href');
  const focus = document.activeElement;
  shortlist.inert = true;
  feedback.hidden = criteria.checkValidity();
  if (!feedback.hidden) {
    feedback.textContent = local('Check the highlighted amounts to update results.','تحقق من القيم المحددة لتحديث النتائج.');
    return;
  }
  const query = new URLSearchParams(new FormData(criteria));
  const url = '/finder?' + query;
  timer = setTimeout(async () => {
    const controller = new AbortController();
    pending = controller;
    try {
      const response = await fetch(url,{headers:{'X-Results':'1'},signal:controller.signal});
      if (!response.ok) throw new Error();
      const html = await response.text();
      if (controller.signal.aborted) return;
      shortlist.innerHTML = html;
      shortlist.inert = false;
      history.replaceState(null,'',url);
      download.href = url + '&export=csv';
      for (const key of ['budget','group','sort','stress']) query.delete(key);
      for (const link of document.querySelectorAll('nav a,.brand')) {
        const path = new URL(link.href).pathname;
        link.href = path === '/finder' ? url : path + '?' + query;
      }
      if (focus.name === 'sort') fields.sort.focus({preventScroll:true});
      if (focus.dataset.group) shortlist.querySelector('[aria-pressed=true]').focus({preventScroll:true});
    } catch (error) {
      if (error.name === 'AbortError') return;
      feedback.hidden = false;
      feedback.textContent = local('Update failed. Check your inputs and retry.','تعذر التحديث. تحقق من البيانات وحاول مجددًا.');
    }
  },140);
}
criteria.oninput = () => updateFinder(true);
criteria.onsubmit = event => {event.preventDefault();updateFinder(true);};
shortlist.onchange = e => {if (e.target.name === 'sort') updateFinder(false);};
shortlist.onclick = e => {
  const button = e.target.closest('[data-group]');
  if (!button) return;
  fields.group.value = button.dataset.group;
  updateFinder(false);
};
