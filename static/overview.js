const records = JSON.parse(document.querySelector('#records').textContent);
const tableRows = [...document.querySelectorAll('tbody tr')];

function showDistrict(name) {
  const row = records.find(item => item.name === name);
  document.querySelector('#districtTitle').textContent = local(name + ' · ' + row.ar,row.ar + ' · ' + name);
  const list = document.querySelector('#details dl');
  list.replaceChildren();
  const fields = {price_m2:'Sale price / m²',rent_m2:'Yearly rent / m²',price:'Purchase price',
    total_cost:'Total cost',annual_rent:'Annual rent',net_income:'Net income',
    gross_yield:'Gross yield',net_yield:'Net yield',sales:'Sales',leases:'Leases'};
  for (const [key, label] of Object.entries(fields)) {
    const term = document.createElement('dt');
    const value = document.createElement('dd');
    term.textContent = local(label,{price_m2:'سعر البيع / م²',rent_m2:'الإيجار السنوي / م²',price:'سعر الشراء',
      total_cost:'التكلفة الإجمالية',annual_rent:'الإيجار السنوي',net_income:'صافي الدخل',
      gross_yield:'العائد الإجمالي',net_yield:'صافي العائد',sales:'المبيعات',leases:'عقود الإيجار'}[key]);
    const amount = row[key].toLocaleString('en-US', {maximumFractionDigits:2});
    value.textContent = key.endsWith('yield') ? row[key].toFixed(4) + '%' :
      amount + (['sales','leases'].includes(key) ? '' : local(' SAR',' ر.س'));
    list.append(term,value);
  }
  linkDistrict('detailAnalyze',name);
  showDialog('details');
}
document.querySelectorAll('.bar,.spot button').forEach(button => {
  button.onclick = () => showDistrict(button.dataset.name);
});
tableRows.forEach(tr => {
  tr.onclick = () => showDistrict(tr.querySelector('button').dataset.name);
});

document.querySelectorAll('[data-mode]').forEach(button => {
  button.onclick = () => {
    document.querySelectorAll('[data-mode]').forEach(option => {
      option.setAttribute('aria-pressed', option === button);
      document.getElementById(option.dataset.mode).hidden = option !== button;
    });
  };
});
document.querySelector('.search input').oninput = event => {
  const query = event.target.value.trim().toLowerCase().replaceAll('-', ' ');
  tableRows.forEach((tr,index) => {
    const row = records[index];
    tr.hidden = !(row.name + ' ' + row.ar).toLowerCase().replaceAll('-', ' ').includes(query);
  });
  document.querySelector('#empty').hidden = tableRows.some(tr => !tr.hidden);
};
document.querySelectorAll('[data-column]').forEach(button => {
  button.onclick = () => {
    const index = Number(button.dataset.column);
    const header = button.parentElement;
    const old = header.getAttribute('aria-sort');
    const ascending = old ? old === 'descending' : index === 0;
    document.querySelector('th[aria-sort]')?.removeAttribute('aria-sort');
    header.setAttribute('aria-sort', ascending ? 'ascending' : 'descending');
    const sorted = [...tableRows].sort((a,b) => {
      const x = a.cells[index], y = b.cells[index];
      const order = index ? Number(x.dataset.value) - Number(y.dataset.value) :
        x.textContent.localeCompare(y.textContent);
      return ascending ? order : -order;
    });
    document.querySelector('tbody').append(...sorted);
  };
});
