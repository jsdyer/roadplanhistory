import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {compare,csv,fiscal,matches,prepare} from '../web/model.mjs';
const data=JSON.parse(readFileSync(new URL('../web/plans.json',import.meta.url)));
const {byKey,projects}=prepare(data);
const argyle=byKey.get('argyle');

test('compare only common fiscal years for the Argyle interchange',()=>{
  assert.equal(fiscal(2029),'2029–30');
  const result=compare(argyle,2025,2026);
  assert.deepEqual(result.overlapping,[2026,2027,2028,2029]);
  assert.deepEqual(result.kept.map(r=>r.year),[2028]);
  assert.deepEqual(result.earlier.map(r=>r.year),[2026,2027]);
  assert.deepEqual(result.later.map(r=>r.year),[2029]);
  assert.deepEqual(argyle.plans.filter(r=>r.edition===2026).map(r=>r.year),[2028,2029,2030]);
  assert.equal(argyle.reports[0].status,'Moved Out');
  assert.equal(argyle.reports[0].year,2025);
  assert.match(argyle.reports[0].url,/highway-plan-2026-27.pdf#page=33$/);
  assert.throws(()=>compare(argyle,2026,2025));
  assert.deepEqual(compare(argyle,2022,2027).overlapping,[]);
});

test('lookup tolerates punctuation, route abbreviations and partial words without matching partial numbers',()=>{
  const keys=(...args)=>matches(projects,...args).map(p=>p.key);
  assert.deepEqual(keys('hwy 103 exit 32'),['argyle']);
  assert.deepEqual(keys('bras d’or'),['seal-island']);
  assert.deepEqual(keys('port hastings','Inverness'),['rotary']);
  assert.deepEqual(keys('Highway 10'),[]);
  assert.deepEqual(keys('aerotech','Hants'),[]);
  assert.deepEqual(keys('','', 'Moved Out').sort(),['argyle','ramps']);
  assert.deepEqual(keys('aerotech','','Completed'),['aerotech']);
  assert.deepEqual(keys('trunk 4','','Completed'),[]);
});

test('keep the different Highway 103 project scopes separate',()=>{
  const early=byKey.get('exits-6-7');
  assert.equal(early.plans.at(-1).edition,2024);
  assert.ok(byKey.get('exits-7-8').plans.every(row=>row.edition<2025));
  assert.ok(byKey.get('exits-6-8').plans.every(row=>row.edition>=2025));
});

test('source order, new editions and custom projects do not change older listings',()=>{
  const extended=structuredClone(data);
  extended.projects.gardens={route:'Route 993',name:'Garden crossing',county:'Kings'};
  extended.sources.unshift({edition:2032,url:'https://example.org/proposal.pdf'});
  extended.rows.push(['gardens',2032,2033,17,4,'']);
  extended.rows.reverse();
  const added=prepare(extended);
  assert.equal(added.editions.at(-1),2032);
  assert.equal(added.byKey.get('gardens').plans[0].url,'https://example.org/proposal.pdf#page=17');
  assert.deepEqual(added.byKey.get('argyle'),argyle);
  assert.equal(byKey.get('aerotech').reports[0].status,'Completed');
});

test('project CSV exports every plan and status once, labels the table and keeps the PDF anchors',()=>{
  assert.equal(csv(argyle).trim().split('\r\n').length,13);
  assert.match(csv(argyle),/"2026–27","2025–26","Status","Moved Out","33","6"/);
  assert.match(csv({...argyle,name:'=suspicious "quoted" entry'}),/"'=suspicious ""quoted"" entry"/);
});
