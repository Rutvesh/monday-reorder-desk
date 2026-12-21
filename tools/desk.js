'use strict';
const data = JSON.parse(document.getElementById('snapshot').textContent);
const $ = id => document.getElementById(id), fmt = n => n.toLocaleString('en-US');
const el = (tag, value='') => { const e=document.createElement(tag); e.textContent=value; return e; };
const text = (id,v) => { $(id).textContent=v; };
const pressed = (id,flag) => $(id).setAttribute('aria-pressed',String(flag));
const bySKU = new Map();
for (const po of data.orders) { if (!bySKU.has(po.sku)) bySKU.set(po.sku,[]); bySKU.get(po.sku).push(po); }
const size=8, state={alerts:true,page:0,sku:null,pct:50,range:28,point:27};
const rest = r => Math.max(0,r.gross_gap-Math.floor(r.open_po_units*state.pct/100));
const sum = (rows,fn) => rows.reduce((a,r)=>a+fn(r),0);
const dayFormat=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',timeZone:'UTC'});
const dateLabel = d => dayFormat.format(new Date(d+'T00:00:00Z'));
const themeNames=['System','Light','Dark']; let theme='System';
try { theme=localStorage.getItem('mrd-theme')||'System'; } catch (_) {}
function setTheme(name) {
  theme=themeNames.includes(name)?name:'System';
  if(theme==='System') delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme=theme.toLowerCase();
  text('themelabel','Theme: '+theme); try {localStorage.setItem('mrd-theme',theme);} catch (_) {}
}
setTheme(theme); $('theme').onclick=()=>setTheme(themeNames[(themeNames.indexOf(theme)+1)%3]);
for(const pct of [0,25,50,75,100]) {
  const l=el('label'), input=el('input'); input.type='radio'; input.className='sr'; input.name='arrival'; input.value=pct; input.checked=pct===state.pct;
  input.onchange=()=>{state.pct=pct;state.page=0;render();}; l.append(input,el('span',pct+'%')); $('assumptions').append(l);
}
text('period',`${dateLabel(data.days[0])} – ${dateLabel(data.days.at(-1))} ${data.days[0].slice(0,4)} · historical window`);
const svgNS='http://www.w3.org/2000/svg';
function svg(tag,attrs,value) { const n=document.createElementNS(svgNS,tag); for(const [k,v] of Object.entries(attrs)) n.setAttribute(k,v); if(value!==undefined)n.textContent=value; return n; }
let chart=null;
function cursor(i) {
  if(!chart)return; const {days,values,x,y,marker,cross}=chart;state.point=Math.max(0,Math.min(i,days.length-1));const k=state.point;
  marker.setAttribute('cx',x(k));marker.setAttribute('cy',y(values[k]));cross.setAttribute('x1',x(k));cross.setAttribute('x2',x(k));
  const msg=`${dateLabel(days[k])} · ${fmt(values[k])} units`;text('readout',msg);
  $('trend').setAttribute('aria-valuenow',k+1);$('trend').setAttribute('aria-valuetext',msg);
}
function drawChart(r) {
  const g=$('trend');const values=data.history[r.sku].slice(-state.range), days=data.days.slice(-state.range);
  const lo=Math.min(0,...values), hi=Math.max(1,...values), x=i=>34+i*347/(values.length-1), y=v=>92-(v-lo)*76/(hi-lo);
  g.replaceChildren();g.setAttribute('role','slider');g.setAttribute('aria-label',`Inspect daily sales for SKU ${r.sku}`);g.setAttribute('aria-valuemin','1');g.setAttribute('aria-valuemax',days.length);
  g.setAttribute('aria-valuenow',state.point+1);
  for(const t of new Set([lo,0,hi])) {g.append(svg('line',{x1:34,x2:381,y1:y(t),y2:y(t),class:'gridline'}),svg('text',{x:29,y:y(t)+4,'text-anchor':'end',class:'axis'},fmt(t)));}
  g.append(svg('text',{x:34,y:115,class:'axis'},dateLabel(days[0])),svg('text',{x:381,y:115,'text-anchor':'end',class:'axis'},dateLabel(days.at(-1))));
  const line=values.map((v,i)=>`${x(i)},${y(v)}`).join(' ');
  g.append(svg('path',{d:`M${x(0)},${y(lo)} L${line.split(' ').join(' L')} L${x(values.length-1)},${y(lo)} Z`,class:'area'}));
  g.append(svg('polyline',{points:line,class:'series'}));
  const cross=svg('line',{y1:12,y2:94,class:'cross'}),marker=svg('circle',{r:4.5,class:'point'});g.append(cross,marker);chart={values,days,x,y,cross,marker};cursor(days.length-1);
  const total=values.reduce((a,b)=>a+b,0);text('charttotal',`${state.range} days · ${fmt(total)} units`);pressed('range7',state.range===7);pressed('range28',state.range===28);
  const fragment=document.createDocumentFragment();days.forEach((day,i)=>{const tr=el('tr'),cell=el('td',fmt(values[i]));cell.className='num';tr.append(el('td',day),cell);fragment.append(tr);});$('daily').replaceChildren(fragment);
}
$('trend').onpointermove=e=>{if(!chart)return;const m=$('trend').getScreenCTM();if(!m)return;const pos=new DOMPoint(e.clientX,e.clientY).matrixTransform(m.inverse());cursor(Math.round((pos.x-34)/347*(chart.values.length-1)));};
$('trend').onkeydown=e=>{const keys={ArrowLeft:state.point-1,ArrowRight:state.point+1,Home:0,End:state.range-1};if(e.key in keys){e.preventDefault();cursor(keys[e.key]);}};
function inspect(r, jump=false) {
  state.sku=r?.sku??null;text('origin',r?r.source:'');text('itemtitle',r?r.item:'No matching product');text('itemid',r?`SKU ${r.sku} / bin ${r.bin}`:'Clear the search or reset the queue.');$('itembody').hidden=!r;
  if(r) {
    text('reason',r.decision||'Healthy · above reorder level');const f=$('facts');f.replaceChildren();
    for(const [label,v] of [['On hand',r.on_hand],['Reorder level',r.reorder_level],['Target stock',r.target_units],['Open PO units',r.open_po_units],['Gross gap',r.gross_gap],[`Gap at ${state.pct}%`,rest(r)]]) {const pair=el('div');pair.append(el('dt',label),el('dd',fmt(v)));f.append(pair);}
    const lines=bySKU.get(r.sku)||[];text('polabel',`Purchase evidence · ${lines.length} open ${lines.length===1?'line':'lines'}`);
    $('polines').replaceChildren(...(lines.length?lines.map(o=>el('li',`PO ${o.po_id} · ordered ${o.order_day} · ${fmt(o.ordered_outers-o.received_outers)} open packs × ${o.units_per_outer} units. No ETA supplied.`)):[el('li','No outstanding units in this extract.')]));drawChart(r);
  } else { chart=null;$('facts').replaceChildren();$('daily').replaceChildren();$('trend').replaceChildren();$('polines').replaceChildren(); }
  for(const b of $('rows').querySelectorAll('button')) {const active=Number(b.dataset.sku)===state.sku;b.setAttribute('aria-pressed',String(active));b.closest('tr').classList.toggle('selected',active);}
  if(jump && matchMedia('(max-width:760px)').matches){$('itemtitle').tabIndex=-1;$('itemtitle').focus({preventScroll:true});document.querySelector('.inspector').scrollIntoView({block:'start'});}
}
for(const n of [7,28]) $('range'+n).onclick=()=>{state.range=n;const r=data.rows.find(v=>v.sku===state.sku);if(r)drawChart(r);};
function render() {
  const selectedSource=$('source').value, pool=selectedSource==='all'?data.rows:data.rows.filter(r=>r.source===selectedSource);
  const alerts=pool.filter(r=>r.flagged), base=state.alerts?alerts:pool;
  const sources=new Map();for(const r of pool)sources.set(r.source,(sources.get(r.source)||0)+1);
  text('provenance','Source scope: '+[...sources].sort(([a],[b])=>a.localeCompare(b)).map(([s,n])=>`${fmt(n)} ${s}`).join(' + '));
  const gross=sum(pool,r=>r.gross_gap), net=sum(pool,rest), covered=Math.max(0,gross-net);
  for(const [id,v] of [['total',pool.length],['flags',alerts.length],['gross',gross],['net',net],['alertcount',alerts.length],['allcount',pool.length]])text(id,fmt(v));
  text('netlabel',`Units if ${state.pct}% arrives on time`);text('scenariohead',`Gap at ${state.pct}%`);pressed('onlyalerts',state.alerts);pressed('allitems',!state.alerts);
  text('covtext',`${fmt(covered)} of ${fmt(gross)} units`);text('needtext',`${fmt(net)} units`);
  $('covbar').style.flexGrow=String(covered);$('needbar').style.flexGrow=String(net);
  const action=$('action'),prevAction=action.value;const actions=[...new Set(base.map(r=>r.decision).filter(Boolean))].sort();
  if(action.dataset.options!==JSON.stringify(actions)){action.replaceChildren(new Option('All actions',''),...actions.map(a=>new Option(a,a)));action.value=actions.includes(prevAction)?prevAction:'';action.dataset.options=JSON.stringify(actions);}
  const chipHost=$('chips');chipHost.replaceChildren();const counts=new Map();for(const r of base)if(r.decision)counts.set(r.decision,(counts.get(r.decision)||0)+1);
  for(const a of actions.sort((x,y)=>counts.get(y)-counts.get(x))){const chip=el('button'),label=el('span',a),n=el('b',fmt(counts.get(a)));chip.type='button';chip.className='chip';chip.append(label,n);chip.setAttribute('aria-pressed',String(action.value===a));chip.onclick=()=>{action.value=action.value===a?'':a;first();};chipHost.append(chip);}
  const q=$('query').value.trim().toLowerCase(), order=$('sort').value;
  const exact=q.match(/^(sku|po|#)\s*#?([0-9]+)$/);
  function matches(r) {
    const orders=bySKU.get(r.sku)||[];
    if(exact) return exact[1]==='po'?orders.some(o=>o.po_id===Number(exact[2])):r.sku===Number(exact[2]);
    return !q||`${r.sku} ${r.item} ${r.bin}`.toLowerCase().includes(q)||orders.some(o=>String(o.po_id).includes(q));
  }
  const visible=base.filter(r=>(!action.value||r.decision===action.value)&&matches(r));
  const value=r=>order==='modelled'?rest(r):r[order];visible.sort((a,b)=>order==='sku'?a.sku-b.sku:value(b)-value(a)||a.sku-b.sku);
  const pages=Math.max(1,Math.ceil(visible.length/size));state.page=Math.min(Math.max(state.page,0),pages-1);const at=state.page*size, onPage=visible.slice(at,at+size);
  const maxGap=Math.max(1,...onPage.map(r=>r.gross_gap)), maxScen=Math.max(1,...onPage.map(rest));
  const rows=document.createDocumentFragment();for(const r of onPage){const tr=el('tr'),td=el('td'),btn=el('button',r.item);btn.className='product';btn.type='button';btn.dataset.sku=r.sku;btn.onclick=()=>inspect(r,true);
    const note=el('span',`#${r.sku} · ${r.source}`);note.className='subline';td.append(btn,note);tr.append(td);
    const onhand=el('td',fmt(r.on_hand));onhand.className='num';tr.append(onhand);
    for(const [v,max,cls] of [[r.gross_gap,maxGap,'gapcell'],[rest(r),maxScen,'gapcell scen']]){const cell=el('td');cell.className='num '+cls;const bar=el('span');bar.className='bar';bar.style.setProperty('--w',Math.round(v/max*100)+'%');const val=el('span',fmt(v));val.className='v';cell.append(bar,val);tr.append(cell);}
    const open=el('td',fmt(r.open_po_units));open.className='num';tr.append(open);
    rows.append(tr);}
  $('rows').replaceChildren(rows);$('empty').hidden=visible.length!==0;text('count',visible.length?`${at+1}–${at+onPage.length} of ${fmt(visible.length)} · Page ${state.page+1} of ${pages}`:'0 products');
  $('prev').disabled=state.page===0;$('next').disabled=state.page+1>=pages;inspect(onPage.find(r=>r.sku===state.sku)||onPage[0]);
}
function first(){state.page=0;render();}
$('onlyalerts').onclick=()=>{state.alerts=true;first();};$('allitems').onclick=()=>{state.alerts=false;first();};$('prev').onclick=()=>{state.page--;render();};$('next').onclick=()=>{state.page++;render();};
$('source').onchange=first;$('query').oninput=first;$('sort').onchange=first;$('action').onchange=first;
$('reset').onclick=()=>{state.alerts=true;$('query').value='';$('action').value='';$('sort').value='gross_gap';first();};
$('back').onclick=()=>{const target=$('rows').querySelector('button[aria-pressed="true"]')||$('query');target.focus({preventScroll:true});$('queue').scrollIntoView({block:'start'});};
render();
