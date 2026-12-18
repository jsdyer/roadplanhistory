export const fiscal = y => y+'–'+String(y+1).slice(-2);
export const editionYears = data => data.sources.map(s=>s.edition).sort((a,b)=>a-b);
export function yearsFrom(year) {
  return Array.from({length:5},(_,i)=>year+i);
}
export function prepare(data) {
  const source = new Map(data.sources.map(s=>[s.edition,s]));
  const projects = Object.entries(data.projects).map(([key,item])=>({...item,key,plans:[],reports:[]}));
  const byKey = new Map(projects.map(item=>[item.key,item]));
  for (const [key,edition,year,page,ordinal,status] of data.rows) {
    const url = source.get(edition).url+'#page='+page;
    const row = {edition,year,page,ordinal,status,url};
    byKey.get(key)[status?'reports':'plans'].push(row);
  }
  for (const project of projects) {
    project.plans.sort((a,b)=>a.edition-b.edition||a.year-b.year);
    project.reports.sort((a,b)=>b.year-a.year);
  }
  return {projects,byKey,editions:editionYears(data)};
}
function words(input) {
  return input.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f'’]/g,'')
    .replace(/\bhwy\b/g,'highway').replace(/\bexits\b/g,'exit')
    .split(/[^a-z0-9]+/).filter(Boolean);
}
export function matches(projects,query,county,status) {
  const tokens = words(query);
  return projects.filter(project=>{
    if (county && project.county!==county) return false;
    if (status && !project.reports.some(r=>r.status===status)) return false;
    const route=words(project.route);
    for (let i=1;i<tokens.length;i++) {
      if (['highway','trunk','route'].includes(tokens[i-1]) && /^\d+$/.test(tokens[i]) && !route.includes(tokens[i])) return false;
    }
    const tags=words([project.name,project.route,project.county].join(' '));
    return tokens.every(token=>tags.some(tag=>/^\d+$/.test(token) ? tag===token : tag.startsWith(token)));
  });
}
export function compare(project,early,late) {
  if (!(early<late)) throw Error('Select editions in chronological order');
  const overlapping=yearsFrom(early).filter(y=>yearsFrom(late).includes(y));
  const rows=edition=>project.plans.filter(row=>row.edition===edition&&overlapping.includes(row.year));
  const before=rows(early),after=rows(late);
  const has=(rows,yr)=>rows.some(r=>r.year===yr);
  return {
    overlapping,
    kept:before.filter(r=>has(after,r.year)),
    earlier:before.filter(r=>!has(after,r.year)),
    later:after.filter(r=>!has(before,r.year))
  };
}
function quote(value) {
  const s=String(value);
  return '"'+(/^[=+@-]/.test(s)?"'":'')+s.replaceAll('"','""')+'"';
}
export function csv(project) {
  const records=[['Route','Work','County','Plan edition','Fiscal year','Table','Reported status','PDF page','Expansion row on page','Source']];
  for (const row of [...project.plans,...project.reports]) {
    records.push([project.route,project.name,project.county,fiscal(row.edition),fiscal(row.year),
      row.status?'Status':'Plan',row.status,row.page,row.ordinal,row.url]);
  }
  return records.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
}
