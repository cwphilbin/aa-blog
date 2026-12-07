// Execute the actual feed routes and public handler with offline data transport.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {build} from 'esbuild';
import assert from 'node:assert/strict';

export async function ownedSnapshots({blog,work,stage,read,reportPost,parseMonthlyReport,renderReport}){
 const markets=[];const rendered={};
 for(const zip of ['93536','90004']){
  const raw=read(zip+'-report.json');
  // The registered private review uses review.invalid image URLs, which the
  // production parser correctly refuses. Adapt only that offline transport,
  // then restore every original chart identifier before rendering/snapshotting.
  // No numbers, prose, roles, image contents or production rules are replaced.
  const input=structuredClone(raw),originalImages=new Map();
  for(const p of input.pages){
   if(!p.chartImageUrl?.startsWith('https://review.invalid/media/'))continue;
   const canonical=`https://aa-zip-metrics-prod.s3.us-east-2.amazonaws.com/reports/${raw.month}/${zip}/page-${String(p.pageNumber).padStart(2,'0')}-chart.png`;
   originalImages.set(canonical,p.chartImageUrl);p.chartImageUrl=canonical;
  }
  const monthly=parseMonthlyReport(input,zip,'private/reviews/content-standard/'+zip+'/narration.json',true);
  assert(monthly,'Registered report did not pass the production parser');
  for(const section of monthly.sections)if(section.imageUrl){assert(originalImages.has(section.imageUrl),'Unregistered fixture chart');section.imageUrl=originalImages.get(section.imageUrl);}
  const post=reportPost(monthly,'https://example.invalid/long-form/'+zip+'.mp4');
  const market={zip,name:raw.neighborhoodNames.name_1+(raw.neighborhoodNames.name_2?' & '+raw.neighborhoodNames.name_2:''),url:'https://agentsautomated.com/market/'+zip,posts:[post]};
  markets.push(market);rendered[zip]=renderReport({market,post,agent:raw.presentation.agent,externalSignup:true,links:{back:'/market/'+zip,full:'/market/'+zip+'/'+post.slug}});
 }
 globalThis.__AA_BLOG_GATE_MARKETS__=markets;
 const plugins=[{name:'offline-data-transport',setup(builder){
  builder.onResolve({filter:/^@aws-sdk\/client-s3$/},()=>({path:'s3',namespace:'no-network'}));
  builder.onLoad({filter:/.*/,namespace:'no-network'},()=>({contents:'export class S3Client{constructor(){throw Error("Production S3 access is disabled in the gate")}};export class ListObjectsV2Command{constructor(){throw Error("S3 disabled")}};export class GetObjectCommand{constructor(){throw Error("S3 disabled")}};',loader:'js'}));
  builder.onResolve({filter:/seat-directory$/},args=>args.importer.endsWith('/src/lib/posts.ts')?{path:'seats',namespace:'fixture-seats'}:undefined);
  builder.onLoad({filter:/.*/,namespace:'fixture-seats'},()=>({contents:'export const aaAgent={};export function seatForZip(){throw Error("Unexpected live seat lookup in feed fixture")}',loader:'js'}));
  builder.onLoad({filter:/\/src\/lib\/posts\.ts$/},args=>{
   let text=fs.readFileSync(args.path,'utf8');const init='const markets = await loadMarkets();';assert.equal(text.split(init).length,2,'Inspect changed production feed initialization');
   return {contents:text.replace(init,'const markets = globalThis.__AA_BLOG_GATE_MARKETS__;'),loader:'ts',resolveDir:path.dirname(args.path)};
  });
 }}];
 const NativeDate=Date;const report=read('93536-report.json');const [year,month]=report.month.split('-').map(Number);const now=NativeDate.UTC(year,month,15);
 globalThis.Date=class extends NativeDate{constructor(...args){super(...(args.length?args:[now]));}static now(){return now;}};
 const feed={};
 try{
  for(const [name,relative] of [['catalog','src/pages/market/reports.json.ts'],['report','src/pages/market/[zip]/report-data.json.ts']]){
   const output=path.join(work,'feed-'+name+'.mjs');
   await build({entryPoints:[path.join(blog,relative)],outfile:output,bundle:true,platform:'node',format:'esm',target:'node24',tsconfigRaw:{},plugins,define:{'process.env.AA_AWS_ACCESS_KEY_ID':'"offline-fixture"','process.env.AA_AWS_SECRET_ACCESS_KEY':'"offline-fixture"'}});
   const route=await import(pathToFileURL(output));
   const snapshot=async response=>({status:response.status,headers:Object.fromEntries(response.headers),body:await response.json()});
   feed[name]=name==='catalog'?await snapshot(route.GET()):await Promise.all(markets.map(m=>snapshot(route.GET({props:{market:m}}))));
  }
 }finally{globalThis.Date=NativeDate;delete globalThis.__AA_BLOG_GATE_MARKETS__;}
 fs.writeFileSync(path.join(stage,'feed.json'),JSON.stringify(feed,null,2)+'\n');
 fs.writeFileSync(path.join(stage,'report-adapter.json'),JSON.stringify(rendered,null,2)+'\n');

 const {default:handler}=await import(pathToFileURL(path.join(blog,'netlify/functions/seat-agents.mjs')));
 const identity=read('agent-identity.json'),presentation=report.presentation.agent;
 const profile={...identity,headshot_url:presentation.photoUrl,cta_type:presentation.cta_type,cta_label:presentation.cta_label,cta_value:presentation.cta_value,email:'private-input-only@example.invalid',stripe_customer_id:'private-input-only'};
 const fallback={...profile,id:'county-fixture-agent',full_name:'County fallback fixture'};
 const county={id:'fixture-county',county:report.presentation.county.replace(/ County$/,''),state:'CA',slug:'los-angeles-ca',is_sellable:true,seat_agent_id:profile.id,subscription_status:'active'};
 const links=['93536','90004'].map(zip=>({zip,county_id:county.id}));
 const owner={zip:'93536',county_id:county.id,agent_id:profile.id};
 const cases={none:{counties:[{...county,seat_agent_id:null}],zip_seat_profiles:[],agents:[],zip_counties:links},county:{counties:[county],zip_seat_profiles:[],agents:[profile],zip_counties:links},zip:{counties:[{...county,seat_agent_id:null}],zip_seat_profiles:[owner],agents:[profile],zip_counties:links},priority:{counties:[{...county,seat_agent_id:fallback.id}],zip_seat_profiles:[owner],agents:[profile,fallback],zip_counties:links}};
 const originalFetch=globalThis.fetch;const env={SUPABASE_URL:process.env.SUPABASE_URL,AA_SUPABASE_SECRET_KEY:process.env.AA_SUPABASE_SECRET_KEY};
 process.env.SUPABASE_URL='https://fixture.invalid';process.env.AA_SUPABASE_SECRET_KEY='gate-only-secret';
 const functions={};
 try{
  for(const [name,data] of Object.entries(cases)){
   globalThis.fetch=async(input,options={})=>{assert(!options.method||options.method==='GET','No writes in gate fixtures');const url=new URL(input);assert.equal(url.origin,'https://fixture.invalid');const table=url.pathname.split('/').at(-1);assert(table in data,'Unexpected function data lookup');return Response.json(data[table]);};
   const response=await handler(new Request('https://review.invalid/.netlify/functions/seat-agents'),{});assert.equal(response.status,200);
   functions[name]={status:response.status,headers:Object.fromEntries(response.headers),body:await response.json()};
  }
  for(const [name,request] of [['method',new Request('https://review.invalid/.netlify/functions/seat-agents',{method:'POST'})],['unavailable',new Request('https://review.invalid/.netlify/functions/seat-agents')]]){
   globalThis.fetch=async()=>new Response('',{status:503});const response=await handler(request,{});functions[name]={status:response.status,headers:Object.fromEntries(response.headers),body:await response.json()};
  }
 }finally{
  globalThis.fetch=originalFetch;for(const [key,value] of Object.entries(env))if(value===undefined)delete process.env[key];else process.env[key]=value;
 }
 const serialized=JSON.stringify(functions);assert(!serialized.includes('private-input-only')&&!serialized.includes('gate-only-secret'),'Private function fields leaked');
 assert.equal(functions.method.status,405);assert.equal(functions.unavailable.status,503);
 fs.writeFileSync(path.join(stage,'functions.json'),JSON.stringify(functions,null,2)+'\n');
}
