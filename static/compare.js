const comparison = document.querySelector('#comparison');
const settings = document.querySelector('#settings form');
const exportButton = document.querySelector('#export');
const errorMessage = document.querySelector('#compareError');
let controller;

function fitShapes() {
  for (const svg of comparison.querySelectorAll('.outline')) {
    const b = svg.querySelector('path').getBBox();
    svg.setAttribute('viewBox', [b.x-3,b.y-3,b.width+6,b.height+6].join(' '));
  }
}
fitShapes();

async function refresh(changes = {}) {
  const params = new URLSearchParams(new FormData(settings));
  for (const el of comparison.querySelectorAll('select')) params.set(el.name,el.value);
  for (const [key,value] of Object.entries(changes)) params.set(key,value);
  const path = '/compare?' + params;
  controller?.abort();
  const job = new AbortController();
  controller = job;
  comparison.setAttribute('aria-busy','true');
  errorMessage.hidden = true;
  exportButton.removeAttribute('href');
  const focus = document.activeElement;
  const selector = focus.dataset.month ? '[data-month="'+focus.dataset.month+'"]' :
    focus.id === 'swap' ? '#swap' : focus.matches('.district-card select') ? 'select[name="'+focus.name+'"]' : null;
  try {
    const response = await fetch(path,{signal:job.signal});
    if (!response.ok) throw new Error();
    const page = new DOMParser().parseFromString(await response.text(),'text/html');
    if (job.signal.aborted) return;
    comparison.replaceChildren(...page.querySelector('#comparison').children);
    fitShapes();
    history.replaceState(null,'',path);
    for (const [key,value] of params) settings.elements.namedItem(key).value = value;
    const otherLinks = page.querySelectorAll('nav a, .brand, #export');
    document.querySelectorAll('nav a, .brand, #export').forEach((link,index) => {
      link.href = otherLinks[index].getAttribute('href');
    });
    if (selector) comparison.querySelector(selector)?.focus({preventScroll:true});
  } catch(error) {
    if (!job.signal.aborted) {
      errorMessage.hidden = false;
      for (const select of comparison.querySelectorAll('select')) select.value = settings.elements[select.name].value;
    }
  } finally {
    if (!job.signal.aborted) comparison.removeAttribute('aria-busy');
  }
}
comparison.onchange = event => {
  const choices = comparison.querySelectorAll('select');
  refresh({first:choices[0].value,second:choices[1].value});
};
comparison.onclick = event => {
  if (event.target.closest('#swap')) refresh({first:comparison.querySelector('[name=second]').value,
                                                second:comparison.querySelector('[name=first]').value});
  const button = event.target.closest('[data-month]');
  if (button) refresh({vacancy:button.dataset.month});
};
function preview(event) {
  const button = event.target.closest('[data-month]');
  if (!button) return;
  const month = event.type === 'focusout' || event.type === 'pointerout' ?
    comparison.querySelector('[aria-pressed=true]').dataset.month : button.dataset.month;
  for (const row of comparison.querySelectorAll('[data-preview]')) row.hidden = row.dataset.preview !== month;
}
for (const type of ['pointerover','pointerout','focusin','focusout']) comparison.addEventListener(type,preview);
