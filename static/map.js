const rows = JSON.parse(document.getElementById('records').textContent);
const city = document.getElementById('city');
const choices = document.querySelector('.choices');
const colors = ['#b3d8ff','#80b9ff','#488ff6','#1c64e8','#113fa8'];
let metric = 'net_yield';
const params = new URLSearchParams(location.search);
let selected = rows.find(row=>row.name===params.get('district'))?.name || rows[0].name;
const form = document.querySelector('#settings form');
function remember(key,value) {
  let input = form.elements.namedItem(key);
  if(!input) {
    input = document.createElement('input');
    input.type = 'hidden';
    input.name = key;
    form.append(input);
  }
  input.value = value;
}
const format = value => value.toLocaleString('en-US',{maximumFractionDigits:2});
const valueText = value => metric === 'net_yield' ? value.toFixed(2)+'%' : format(value);

// Label offsets keep the district names apart. The dots stay inside the outlines.
const offsets = {
  'Al-Arid':[-64,-16],'Al-Qairawan':[-81,-26],'Al-Malqa':[-74,5],
  'Al-Narjis':[31,-110],'Al-Yasmin':[-10,-48],'Al-Rimal':[54,-11],
  'Al-Munsiyah':[49,-57],'Al-Yarmuk':[114,20],'Al-Janadriyah':[43,4],
  'Al-Qadisiyah':[81,-10],'Al-Khaleej':[65,36],'Al-Rawdah':[76,43],
  'Dhahrat Laban':[-45,-23],'Tuwaiq':[-52,10],'Al-Suwaidi':[-63,-6],
  'Al-Hazm':[-55,-9],'Okaz':[-47,22],'Badr':[25,42],
  'Al-Aziziyah':[80,-19],'Al-Dar Al-Baida':[59,22]
};
for (const tag of city.querySelectorAll('.tag')) {
  const [dx,dy] = offsets[tag.dataset.district];
  const text = tag.querySelector('text');
  text.setAttribute('x',dx);
  text.setAttribute('y',dy+5);
  text.setAttribute('text-anchor',dx<0?'end':'start');
  tag.querySelector('path').setAttribute('d','M0 0L'+(dx-Math.sign(dx)*6)+' '+dy);
}
for (const color of colors) {
  const swatch = document.createElement('i');
  swatch.style.background = color;
  document.querySelector('.swatches').append(swatch);
}

function selectDistrict(name) {
  selected = name;
  remember('district', name);
  params.set('district',name);
  history.replaceState(null,'',location.pathname+'?'+params);
  const comparison = new URL(document.getElementById('compareNav').href);
  comparison.searchParams.set('first',name);
  document.getElementById('compareNav').href = comparison.href;
  linkDistrict('mapAnalyze',name);
  linkDistrict('analyzeNav',name);
  const row = rows.find(item => item.name === name);
  document.getElementById('name').textContent = local(row.name,row.ar);
  document.getElementById('arabic').textContent = local(row.ar,row.name);
  for (const element of document.querySelectorAll('.figures strong')) {
    const value = row[element.id];
    element.textContent = element.id.endsWith('yield') ? value.toFixed(2)+'%' : format(value);
  }
  city.querySelectorAll('[data-district]').forEach(el => el.classList.toggle('selected',el.dataset.district===name));
  for (const button of choices.querySelectorAll('button')) {
    button.setAttribute('aria-pressed',button.dataset.pick===name);
  }
}
function updateMap(key) {
  metric = key;
  remember('metric',key);
  params.set('metric',key);
  history.replaceState(null,'',location.pathname+'?'+params);
  const sorted = [...rows].sort((a,b)=>b[key]-a[key]);
  const low = sorted.at(-1)[key], high = sorted[0][key];
  document.getElementById('low').textContent = valueText(low);
  document.getElementById('high').textContent = valueText(high);
  document.getElementById('unit').textContent = {net_yield:local('Net yield','صافي العائد'),price_m2:local('SAR / m²','ر.س / م²'),rent_m2:local('SAR / m² yearly','ر.س / م² سنويًا')}[key]+' ↓';
  for (const tab of document.querySelectorAll('[data-metric]')) {
    tab.setAttribute('aria-pressed',tab.dataset.metric===key);
  }
  for (const row of sorted) {
    const area = city.querySelector('.area[data-district="'+row.name+'"]');
    const shade = Math.round(4*(row[key]-low)/(high-low || 1));
    area.style.setProperty('--fill',colors[shade]);
    const value = valueText(row[key]);
    area.setAttribute('aria-label',local(row.name,row.ar)+' · '+value+(key==='net_yield'?'':local(' SAR/m²',' ر.س/م²')));
    const button = choices.querySelector('[data-pick="'+row.name+'"]');
    button.querySelector('strong').textContent = value;
    choices.append(button);
  }
  choices.scrollTop=0;
}
document.querySelectorAll('[data-metric]').forEach(tab=>tab.onclick=()=>updateMap(tab.dataset.metric));
function search(query) {
  const normalize = text=>text.toLowerCase().replaceAll('-',' ').trim();
  let count=0;
  for (const row of rows) {
    const match = normalize(row.name+' '+row.ar).includes(normalize(query));
    choices.querySelector('[data-pick="'+row.name+'"]').hidden=!match;
    if(match) count++;
  }
  document.getElementById('count').textContent=count;
  choices.querySelector('p').hidden=count>0;
}
const input=document.querySelector('.directory input');
input.oninput=()=>search(input.value);
input.onkeydown=e=>{
  if(e.key==='Enter') choices.querySelector('button:not([hidden])')?.click();
};

// Camera coordinates use the same units as the district outlines.
const clamp = (n,lo,hi)=>Math.max(lo,Math.min(hi,n));
const home = {x:7,y:-92,z:1};
let camera = {...home}, goal = {...home}, frame;
const tags = [...city.querySelectorAll('.tag')].map(el=>{
  const point = el.transform.baseVal[0].matrix;
  return {el,x:point.e,y:point.f};
});
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const tooltip = document.createElement('div');
tooltip.className='map-tip';
tooltip.hidden=true;
city.parentElement.append(tooltip);

function constrain(pos) {
  const z = clamp(pos.z,1,6);
  const dx=395*(1-1/z)+85, dy=345*(1-1/z)+65;
  return {x:clamp(pos.x,home.x-dx,home.x+dx),y:clamp(pos.y,home.y-dy,home.y+dy),z};
}
function draw(next) {
  const resized = next.z !== camera.z;
  camera=next;
  const {x,y,z}=camera;
  city.setAttribute('viewBox',[x-395/z,y-345/z,790/z,690/z].join(' '));
  if (resized) {
    for (const {el,x,y} of tags) el.setAttribute('transform','translate('+x+' '+y+') scale('+Math.pow(z,-.72)+')');
  }
}
function moveTo(pos, instant=false) {
  tooltip.hidden=true;
  goal=constrain(pos);
  cancelAnimationFrame(frame);
  if (instant || reduce.matches) {draw(goal);return;}
  const start=camera, time=performance.now();
  function tick(now) {
    const t=clamp((now-time)/230,0,1);
    if(t===1){draw(goal);return;}
    const mix=k=>goal[k]+(start[k]-goal[k])*Math.pow(1-t,3);
    draw({x:mix('x'),y:mix('y'),z:mix('z')});
    frame=requestAnimationFrame(tick);
  }
  frame=requestAnimationFrame(tick);
}
// Keep the point under the cursor stationary when zooming.
function offset(event) {
  const box=city.getBoundingClientRect();
  const fit=Math.min(box.width/790,box.height/690);
  return {x:(event.clientX-box.left-box.width/2)/fit,y:(event.clientY-box.top-box.height/2)/fit};
}
function zoom(factor,point={x:0,y:0}) {
  const z=clamp(goal.z*factor,1,6);
  const shift=1/goal.z-1/z;
  moveTo({x:goal.x+point.x*shift,y:goal.y+point.y*shift,z});
}
document.getElementById('plus').onclick=()=>zoom(1.45);
document.getElementById('minus').onclick=()=>zoom(1/1.45);
document.getElementById('fit').onclick=()=>moveTo(home);
city.addEventListener('wheel',e=>{
  const delta=e.deltaY*(e.deltaMode===1?16:1);
  if(goal.z===1 && delta>0 && !e.ctrlKey)return;
  e.preventDefault();
  zoom(Math.exp(-clamp(delta,-160,160)*.003),offset(e));
},{passive:false});
city.ondblclick=e=>zoom(1.7,offset(e));
city.onkeydown=e=>{
  const step=75/goal.z;
  const actions={'+':()=>zoom(1.45),'=':()=>zoom(1.45),'-':()=>zoom(1/1.45),Home:()=>moveTo(home),
    ArrowLeft:()=>moveTo({...goal,x:goal.x-step}),ArrowRight:()=>moveTo({...goal,x:goal.x+step}),
    ArrowUp:()=>moveTo({...goal,y:goal.y-step}),ArrowDown:()=>moveTo({...goal,y:goal.y+step})};
  if(Object.hasOwn(actions,e.key)){e.preventDefault();actions[e.key]();}
};

const pointers=new Map();
let gesture, candidate;
function fingers(){
  const [a,b=a]=pointers.values();
  return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,distance:Math.hypot(a.x-b.x,a.y-b.y)};
}
city.onpointerdown=e=>{
  if(e.button!==0)return;
  moveTo(camera,true);
  city.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,offset(e));
  candidate=pointers.size===1?e.target.closest('[data-district]')?.dataset.district:null;
  gesture={origin:fingers(),start:camera};
};
city.onpointermove=e=>{
  if(!pointers.has(e.pointerId)){
    const district=e.target.closest('[data-district]');
    tooltip.hidden=!district||e.pointerType==='touch';
    if(!tooltip.hidden){
      const row=rows.find(item=>item.name===district.dataset.district);
      tooltip.textContent=local(row.name,row.ar)+' · '+valueText(row[metric])+(metric==='net_yield'?'':local(' SAR/m²',' ر.س/م²'));
      const box=city.getBoundingClientRect();
      tooltip.style.left=clamp(e.clientX-box.left+14,5,box.width-tooltip.offsetWidth-6)+'px';
      tooltip.style.top=Math.max(4,e.clientY-box.top-46)+'px';
    }
    return;
  }
  pointers.set(e.pointerId,offset(e));
  const now=fingers(), {origin,start}=gesture;
  if(pointers.size===1 && Math.hypot(now.x-origin.x,now.y-origin.y)<5)return;
  candidate=null;
  const z=clamp(start.z*(origin.distance ? now.distance/origin.distance : 1),1,6);
  moveTo({x:start.x+origin.x/start.z-now.x/z,y:start.y+origin.y/start.z-now.y/z,z},true);
};
city.onpointerleave=()=>tooltip.hidden=true;
city.onpointerup=city.onpointercancel=e=>{
  if(!pointers.delete(e.pointerId))return;
  if(pointers.size)gesture={origin:fingers(),start:camera};
  if(candidate && e.type==='pointerup'){
    selectDistrict(candidate);
    input.value='';
    search('');
    const active=choices.querySelector('[aria-pressed=true]');
    const y=active.offsetTop;
    if(y<choices.scrollTop||y+active.offsetHeight>choices.scrollTop+choices.clientHeight)
      choices.scrollTop=y-choices.clientHeight/2+active.offsetHeight/2;
  }
  candidate=null;
};
for(const button of choices.querySelectorAll('button')){
  button.onclick=()=>{
    selectDistrict(button.dataset.pick);
    const point=tags.find(tag=>tag.el.dataset.district===selected);
    moveTo({x:point.x,y:point.y,z:Math.max(camera.z,1.75)});
    if(city.getBoundingClientRect().bottom<125)document.querySelector('.map-panel').scrollIntoView({behavior:reduce.matches?'instant':'smooth'});
  };
}
for(const el of city.querySelectorAll('[data-district]')){
  const related=city.querySelectorAll('[data-district="'+el.dataset.district+'"]');
  el.onpointerenter=()=>related.forEach(item=>item.classList.add('over'));
  el.onpointerleave=()=>related.forEach(item=>item.classList.remove('over'));
}
for(const title of city.querySelectorAll('title'))title.remove();
const requestedMetric = params.get('metric');
updateMap(['price_m2','rent_m2'].includes(requestedMetric) ? requestedMetric : metric);
selectDistrict(selected);
