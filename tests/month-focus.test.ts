import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {attachMonthlyReports} from '../src/lib/monthly-reports.ts';
import {parseMonthlyReport} from '../src/lib/monthly-report.ts';
import {renderReport,youtubeEmbedUrl} from '../public/embed/report-kit/render.js';

function fixture(){
 const raw=JSON.parse(readFileSync(new URL('../approved-content-baseline/render-inputs/90004-report.json',import.meta.url),'utf8'));
 delete raw.privateArtifacts;delete raw.reviewSetId;
 for(const p of raw.pages)if(p.chartImageUrl?.startsWith('https://review.invalid/'))p.chartImageUrl=`https://aa-zip-metrics-prod.s3.us-east-2.amazonaws.com/reports/${raw.month}/${raw.zip}/page-${p.pageNumber}-chart.png`;
 const report=parseMonthlyReport(raw,raw.zip,'fixture')!;assert.ok(report);
 const post={id:raw.month+'-market-update',slug:'october-2026-market-update',title:raw.title,date:raw.month+'-15',summary:raw.tldr,videoUrl:'',bodyHtml:'<img src="'+report.sections[0].imageUrl+'">',slideImages:[],metrics:{}};
 return {raw,report,post};
}
async function load(patch={},matching=true){
 const {raw,post}=fixture();Object.assign(post,patch);if(!matching)post.bodyHtml='An unrelated article';
 const market:any={zip:raw.zip,posts:[post]};
 const key=`reports/${raw.month}/${raw.zip}/narration.json`;
 await attachMonthlyReports([market],{send:async(command:any)=>command.input.Key?{Body:{transformToString:async()=>JSON.stringify(raw)}}:{Contents:[{Key:key}]}} as any);
 return market;
}
const section=(html:string)=>html.match(/<section class="aa-film">[\s\S]*?<\/section>/)![0];
const html=(market:any)=>renderReport({market,post:market.posts[0],agent:null});

test('same-ZIP/month published Short survives report attachment and wins over long-form',async()=>{
 const market=await load({shortsVideoUrl:'https://www.youtube.com/watch?v=sPh7Ri3R5Xo',videoUrl:'https://example.invalid/long.mp4'});
 assert.equal(market.posts[0].shortsVideoUrl,'https://www.youtube.com/watch?v=sPh7Ri3R5Xo');
 const film=section(html(market));assert.match(film,/youtube-nocookie.com\/embed\/sPh7Ri3R5Xo/);assert.match(film,/aspect-ratio:9\/16/);assert.doesNotMatch(film,/long\.mp4/);
});
test('direct Short uses a vertical native player and keeps all markup outside the film unchanged',async()=>{
 const market=await load({shortsVideoUrl:'https://example.invalid/short.mp4',videoUrl:'https://example.invalid/long.mp4'});
 const before=html(market),film=section(before);assert.match(film,/<video controls playsinline/);assert.match(film,/src="https:\/\/example.invalid\/short.mp4"/);assert.match(film,/aspect-ratio:9\/16/);
 delete market.posts[0].shortsVideoUrl;const after=html(market);
 assert.equal(before.replace(section(before),''),after.replace(section(after),''));assert.match(section(after),/long\.mp4/);assert.doesNotMatch(section(after),/9\/16|iframe/);
});
test('missing Short retains published long-form, including its actual YouTube URL',async()=>{
 for(const videoUrl of ['https://example.invalid/long.mp4','https://www.youtube.com/watch?v=MHBsg4q_Ops']){
  const market=await load({shortsVideoUrl:'',videoUrl});assert.equal(market.posts[0].videoUrl,videoUrl);assert.equal(market.posts[0].shortsVideoUrl,undefined);
  const film=section(html(market));assert.doesNotMatch(film,/9\/16|not been published/);assert.match(film,videoUrl.endsWith('.mp4')?/long\.mp4/:/embed\/MHBsg4q_Ops/);
 }
});
test('no published video shows the exact ZIP Short message without long-form wording',async()=>{
 const market=await load();assert.match(section(html(market)),/<p class="aa-muted">This ZIP's Short hasn't been published yet\.<\/p>/);assert.doesNotMatch(section(html(market)),/<iframe|<video|long[ -]form/i);
});
test('unrelated package or month cannot supply either video',async()=>{
 for(const [patch,matching] of [[{shortsVideoUrl:'https://example.invalid/short.mp4',videoUrl:'https://example.invalid/long.mp4'},false],[{shortsVideoUrl:'https://example.invalid/short.mp4',date:'2026-09-15'},true]] as const){
  const market=await load(patch,matching);assert.equal(market.posts[0].shortsVideoUrl,undefined);assert.equal(market.posts[0].videoUrl,'');
 }
});
test('unsafe or unpublished Short URLs fall back safely; YouTube frames use only validated IDs',async()=>{
 for(const url of ['javascript:alert(1)','https://user:pass@example.invalid/short.mp4','/short.mp4','https://example.invalid/short.mp4?unverified=1']){
  const market=await load({shortsVideoUrl:url,videoUrl:'https://example.invalid/long.mp4'});assert.equal(market.posts[0].shortsVideoUrl,undefined);assert.match(section(html(market)),/long\.mp4/);
 }
 for(const url of ['https://www.youtube.com/watch?v=sPh7Ri3R5Xo','https://youtu.be/sPh7Ri3R5Xo','https://www.youtube.com/shorts/sPh7Ri3R5Xo','https://www.youtube-nocookie.com/embed/sPh7Ri3R5Xo'])assert.equal(youtubeEmbedUrl(url),'https://www.youtube-nocookie.com/embed/sPh7Ri3R5Xo');
 for(const url of ['http://www.youtube.com/watch?v=sPh7Ri3R5Xo','https://youtube.com.evil.invalid/watch?v=sPh7Ri3R5Xo','https://user@youtube.com/watch?v=sPh7Ri3R5Xo','https://www.youtube.com/watch?v=bad','https://www.youtube.com/embed/sPh7Ri3R5Xo/other','https://www.youtube.com:444/watch?v=sPh7Ri3R5Xo'])assert.equal(youtubeEmbedUrl(url),'');
});
