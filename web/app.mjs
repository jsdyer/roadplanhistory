import {compare,csv,fiscal,matches,prepare,yearsFrom} from './model.mjs';
const $=id=>document.getElementById(id);
function elem(tag,text,cls) {
  const el=document.createElement(tag);
  if (text!==undefined) el.textContent=text;
  if (cls) el.className=cls;
  return el;
}
function link(href,label) {
  const a=elem('a',label);
  a.href=href;
  return a;
}
function sourceLink(r,label) {
  const a=link(r.url,label);
  a.title=fiscal(r.edition)+' edition · PDF page '+r.page+' · expansion row '+r.ordinal;
  if (r.edition===2022) {
    a.href='#archive-2022';
    a.title+=' · archive reference';
    return a;
  }
  a.target='_blank';
  a.rel='noreferrer';
  return a;
}
function option(select,value,text) {
  select.add(new Option(text,value));
}
function button(text,fn) {
  const b=elem('button',text);
  b.type='button';
  b.addEventListener('click',fn);
  return b;
}
function chips(rows) {
  const group=elem('span');
  for (const row of rows) group.append(sourceLink(row,fiscal(row.year)));
  return group;
}
function renderChange(project) {
  const first=+$('earlier').value,last=+$('later').value;
  const {overlapping,kept,earlier,later}=compare(project,first,last);
  const out=$('difference');
  out.replaceChildren();
  if (!overlapping.length) {
    out.append(elem('p','These plans cover different fiscal years. Select closer editions.'));
    return;
  }
  out.append(elem('p','Shared period · '+overlapping.map(fiscal).join(', ')));
  for (const [label,rows] of [['In both plans',kept],['Earlier only',earlier],['Later only',later]]) {
    const line=elem('div');
    line.append(elem('strong',label),rows.length?chips(rows):elem('span','None'));
    out.append(line);
  }
}
function calendar(project,editions) {
  const table=$('calendar');
  const cols=[...new Set(editions.flatMap(yearsFrom))];
  const header=elem('tr');
  for (const title of ['Edition',...cols]) {
    const th=elem('th',title);
    th.scope='col';
    if (typeof title==='number') {
      th.replaceChildren(elem('span',String(title).slice(0,-2),'century'),String(title).slice(-2));
      th.title=fiscal(title);
    }
    header.append(th);
  }
  const body=elem('tbody');
  for (const ed of editions) {
    const tr=elem('tr'),th=elem('th',fiscal(ed));
    th.scope='row';
    tr.append(th);
    for (const y of cols) {
      const row=project.plans.find(r=>r.edition===ed&&r.year===y);
      const td=elem('td');
      if (row) {
        const a=sourceLink(row,'●');
        a.dataset.page='p. '+row.page;
        a.setAttribute('aria-label',fiscal(y)+' listed in '+a.title+(row.edition===2022?'':' (opens PDF in a new tab)'));
        td.append(a);
      } else {
        const inside=yearsFrom(ed).includes(y);
        if (!inside) td.className='outside';
        else td.append(elem('span','–','dash'));
        td.append(elem('span',inside?'No listing':'Outside plan','sr'));
      }
      tr.append(td);
    }
    body.append(tr);
  }
  table.replaceChildren(header,body);
}
function reports(project) {
  const section=$('status-history');
  section.replaceChildren();
  for (const report of project.reports) {
    const line=elem('div');
    line.append(elem('span',fiscal(report.year)),elem('strong',report.status),
      sourceLink(report,fiscal(report.edition)+(report.edition===2022?' archive · p. ':' PDF · p. ')+report.page+' ↗'));
    section.append(line);
  }
  if (!project.reports.length) section.append(elem('p','No status entry in these editions. The reports only cover previous fiscal years.'));
}
function highlight(project,edition) {
  const times=project.plans.filter(r=>r.edition===edition);
  const out=$('highlight'), recent=project.reports[0];
  const dates=elem('div');
  dates.append(elem('strong',fiscal(edition)+' plan'));
  dates.append(times.length?chips(times):elem('span','No listing'));
  const status=elem('div');
  status.append(elem('strong','Last reported year'));
  if (recent) status.append(sourceLink(recent,fiscal(recent.year)+' · '+recent.status));
  else status.append(elem('span','No status entry'));
  out.replaceChildren(dates,status);
}
function run(data) {
  const {projects,byKey,editions}=prepare(data);
  let current;
  const panel=$('panel'),results=$('matches');
  const latest=editions.at(-1);
  for (const county of [...new Set(projects.map(p=>p.county))].sort()) option($('county'),county,county);
  const states=[...new Set(projects.flatMap(p=>p.reports.map(r=>r.status)))];
  for (const status of states.sort()) option($('status'),status,status);
  for (const ed of editions.slice(0,-1)) option($('earlier'),ed,fiscal(ed));
  $('earlier').value=editions.at(-2);
  function refreshLater() {
    const previous=+$('later').value;
    $('later').replaceChildren();
    for (const ed of editions.filter(e=>e>+$('earlier').value)) option($('later'),ed,fiscal(ed));
    $('later').value=previous>+$('earlier').value?previous:latest;
    if (current) renderChange(current);
  }
  refreshLater();
  $('earlier').onchange=refreshLater;
  $('later').onchange=()=>renderChange(current);
  function projectLink(p) {
    return link('#project='+p.key,p.route+' · '+p.name);
  }
  function select(project,scroll=false) {
    current=project;
    panel.hidden=!project;
    document.querySelector('a[href="#panel"]').hidden=!project;
    for (const b of results.querySelectorAll("button")) b.setAttribute('aria-pressed',String(project?.key===b.value));
    if (!project) return;
    $('route').textContent=project.route+' / '+project.county;
    $('project-title').textContent=project.name;
    $('permalink').href='#project='+project.key;
    $('context').textContent=project.note||'';
    $('context').hidden=!project.note;
    $('related').replaceChildren(...(project.related||[]).map(key=>projectLink(byKey.get(key))));
    const guide=document.querySelector('#project-guides a[data-guide="'+project.key+'"]');
    if (guide) $('related').append(link(guide.href,'Read the timeline through the 2027–28 plan'));
    if (project.key==='argyle' || project.key==='seal-island') {
      const seal=project.key==='seal-island';
      $('related').append(link('https://coolcode.ca/highwayframe/#area=ns&q='+(seal?'Seal+Island':'103'),
        seal?'Seal Island cameras ↗':'Highway 103 cameras ↗'),
        elem('span','Route cameras cannot confirm project progress.'));
    }
    highlight(project,latest);
    calendar(project,editions);
    renderChange(project);
    reports(project);
    if ((scroll || location.hash.startsWith('#project=')) && location.hash!==('#project='+project.key)) {
      history.replaceState(null,'','#project='+project.key);
    }
    if (scroll) {
      panel.focus({preventScroll:true});
      panel.scrollIntoView({block:'start'});
    }
  }
  function filter(wanted) {
    const list=matches(projects,$('search').value,$('county').value,$('status').value);
    $('count').textContent=list.length+' of '+projects.length+' records';
    results.replaceChildren();
    for (const project of list) {
      const b=button('',()=>select(project,true));
      b.value=project.key;
      b.append(elem('small',project.route+' · '+project.county),elem('span',project.name));
      results.append(b);
    }
    if (!list.length) results.append(elem('p','No matches. Try a highway number, a different status or Reset.'));
    results.scrollTop=0;
    select(list.includes(wanted)?wanted:list[0]);
  }
  for (const id of ['search','county','status']) $(id).addEventListener('input',()=>filter());
  function reset(project) {
    for (const id of ['search','county','status']) $(id).value='';
    filter(project);
  }
  function openLink() {
    const project=byKey.get(location.hash.slice(9));
    if (!location.hash.startsWith('#project=')) return;
    reset(project||byKey.get(data.start));
    if (project) select(project,true);
    else $('count').textContent='Unknown project. Showing the example.';
  }
  window.addEventListener('hashchange',openLink);
  for (const id of ['related','shortcuts']) $(id).onclick=event=>{
    const anchor=event.target.closest('a');
    if (anchor && anchor.origin===location.origin && anchor.hash===location.hash) openLink();
  };
  $('reset').onclick=()=>{reset(byKey.get(data.start));$('search').focus();};
  $('permalink').onclick=event=>{
    if (event.currentTarget.hash===location.hash) select(current,true);
  };
  $('save').onclick=()=>{
    const url=URL.createObjectURL(new Blob(['\uFEFF',csv(current)],{type:'text/csv;charset=utf-8'}));
    const a=link(url,'Download');
    a.download='road-plan-'+current.key+'.csv';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  };
  $('print').onclick=()=>window.print();
  $('shortcuts').replaceChildren(...data.shortcuts.map(key=>projectLink(byKey.get(key))));
  const statuses=projects.reduce((sum,p)=>sum+p.reports.length,0);
  const dates=[...new Set(data.sources.map(s=>s.retrieved))];
  $('coverage').textContent=projects.length+' project histories · '+(data.rows.length-statuses)+' planned listings · '+
    statuses+' reported statuses · PDFs retrieved '+dates.join(', ');
  $('library').replaceChildren();
  for (const s of [...data.sources].sort((a,b)=>b.edition-a.edition)) {
    const rows=data.rows.filter(r=>r[1]===s.edition),reports=rows.filter(r=>r[5]).length;
    const a=s.edition===2022?link('#archive-2022','2022–23 archive'):link(s.url,fiscal(s.edition)+' PDF ↗');
    a.append(elem('small',(rows.length-reports)+' listings · '+reports+' statuses'));
    $('library').append(a);
  }
  $('loading').hidden=true;
  $('work').hidden=$('examples').hidden=false;
  if (location.hash.startsWith('#project=')) openLink();
  else filter(byKey.get(data.start));
  if (location.hash==='#sources') $('sources').scrollIntoView({block:'start'});
}
fetch('./plans.json',{credentials:'omit',referrerPolicy:'no-referrer'}).then(res=>{
  if (!res.ok) throw Error('Plan archive unavailable');
  return res.json();
}).then(run).catch(()=>{
  $('loading').hidden=false;
  $('loading').textContent='The archive could not open. Reload this page or use the provincial plans below.';
});
