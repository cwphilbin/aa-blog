import test from 'node:test';
import assert from 'node:assert/strict';
import {postImage,reportImage} from '../public/embed/report-kit/report-image.js';
import {renderCard} from '../public/embed/report-kit/render.js';
import {reportPost} from '../src/lib/monthly-report.ts';

const cases=[
  ['days on market','Median days on market','06'],
  ['home sales','Homes sold','07'],
  ['homes for sale','Available homes','05'],
  ['home values','Median sale prices','03'],
  ['price per sq ft','Price per square foot','04'],
];
const url=(zip,page)=>`https://aa-zip-metrics-prod.s3.us-east-2.amazonaws.com/reports/2026-10/${zip}/page-${page}-chart.png`;
function report(stat,zip='01431'){
  return {month:'2026-10',label:'October 2026',headline:`Example (${zip}) ${stat} rose 10% vs last year`,tldr:'Test summary.',sections:[
    {title:'Sales above, at and below asking',imageUrl:url(zip,'08'),text:'Test narration.'},
    {title:'Sale-to-list percentage',imageUrl:url(zip,'10'),text:'Test narration.'},
    ...cases.map(([,title,page])=>({title,alt:title,imageUrl:url(zip,page),text:'Test narration.'})),
  ]};
}
for(const [stat,label,page] of cases){
  test(`${stat} selects the existing ${label} chart at the post source and in full/catalog cards`,()=>{
    for(const zip of ['01431','93536']){
      const r=report(stat,zip),before=structuredClone(r),p=reportPost(r);
      assert.equal(reportImage(r),url(zip,page));
      assert.deepEqual(p.slideImages,[url(zip,page)]);
      assert.equal(postImage(p),url(zip,page));
      for(const post of [p,{...p,monthlyReport:undefined}]){
        const html=renderCard({zip,name:'Example'},post);
        assert.ok(html.includes(`src="${url(zip,page)}"`));
        assert.ok(!html.includes('page-08-chart.png'));
      }
      assert.deepEqual(r,before,'Selecting the preview must not change report text, sections or chart order');
    }
  });
}
test('the displayed post title wins over stale cover images or a different report headline',()=>{
  const r=report('home sales'),p={...reportPost(r),title:'Example (01431) days on market rose 10% vs last year',slideImages:[url('01431','08')]};
  assert.equal(postImage(p),url('01431','06'));
  assert.ok(renderCard({zip:'01431',name:'Example'},p).includes(`src="${url('01431','06')}"`));
});
test('matching uses chart alt labels when section titles are takeaways, independent of section order',()=>{
  const r=report('days on market');r.sections.reverse();r.sections.find(s=>s.alt==='Median days on market').title='A saved takeaway';
  assert.equal(reportImage(r),url('01431','06'));
});
test('an unavailable headline chart never falls back to an unrelated chart or stale slide image',()=>{
  const r=report('days on market');r.sections=r.sections.filter(s=>s.alt!=='Median days on market');
  assert.equal(reportImage(r),undefined);assert.deepEqual(reportPost(r).slideImages,[]);
  assert.equal(postImage({...reportPost(r),slideImages:[url('01431','08')]}),undefined);
});
test('legacy nonmonthly posts and non-stat review titles retain their existing image fallback',()=>{
  assert.equal(postImage({slideImages:['',' ',url('01431','03')]}),url('01431','03'));
  const r=report('home sales');r.headline='Existing review title';assert.equal(reportImage(r),r.sections[0].imageUrl);
});
test('place names do not determine the selected headline stat',()=>{
  const r=report('home sales');r.headline='Days on Market (01431) home values fell 10% vs last year';
  assert.equal(reportImage(r),url('01431','03'));
});
