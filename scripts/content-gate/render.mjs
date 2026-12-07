// Review only aa-blog-owned outputs using the actual production renderers.
// Provider-authored body HTML is an approved fixed input, not a second writer.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {reportPost,parseMonthlyReport} from '../../src/lib/monthly-report.ts';
import {domainPage} from '../../src/server/agent-domain-page.mjs';
import {neighborhoodLabel} from '../../public/embed/neighborhoods.js';
import {signup,renderReport} from '../../public/embed/report-kit/render.js';
import {siteHeaderMarkup,mountSiteHeader} from '../../public/embed/report-kit/site-header.js';
import {ownedSnapshots} from './snapshots.mjs';
const blog=path.resolve(fileURLToPath(new URL('../../',import.meta.url)));
const esc=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeJson=value=>JSON.stringify(value).replace(/</g,'\\u003c');
export function chromeFragments(){
 const css=fs.readFileSync(path.join(blog,'public/embed/report-kit/design.css'),'utf8');
 const bar='<div class="aa-design" data-aa-signup-bar>'+signup()+'</div>';
 const behavior=`const siteHeaderMarkup=${safeJson(siteHeaderMarkup)};(${mountSiteHeader.toString()})();const bar=document.querySelector('.aa-signup');new ResizeObserver(()=>document.documentElement.style.setProperty('--aa-signup-height',Math.ceil(bar.getBoundingClientRect().height)+'px')).observe(bar);document.addEventListener('submit',e=>e.preventDefault(),true);`;
 return {head:'<style>'+css+'</style></head>',body:'<body>'+siteHeaderMarkup+bar,end:'<script>'+behavior+'</script></body>'};
}
async function main(){
 const argv=process.argv.slice(2),arg=name=>argv[argv.indexOf(name)+1];
 const work=path.resolve(arg('--work')),stage=path.resolve(arg('--output'));
 const baseline=path.join(blog,'approved-content-baseline');
 const storedChrome=JSON.parse(fs.readFileSync(path.join(baseline,'aa-blog/provider-chrome.json'),'utf8'));
 const providerInput=file=>{
  let html=fs.readFileSync(path.join(baseline,file),'utf8');
  for(const [key,replacement] of [['head','</head>'],['body','<body>'],['end','</body>']]){
   if(html.split(storedChrome[key]).length!==2)throw Error('Approved provider/chrome boundary changed: '+file+' '+key);
   html=html.replace(storedChrome[key],replacement);
  }
  return html;
 };
 const read=name=>JSON.parse(fs.readFileSync(path.join(work,name),'utf8'));
 const media=read('html-media.json');
 const inline=html=>html.replace(/(<img\b[^>]*\bsrc=")([^"]+)(")/g,(all,start,url,end)=>{const key=url.replaceAll('&amp;','&');if(key.startsWith('data:'))return all;if(!media[key])throw Error('Missing approved inline image: '+key);return start+media[key]+end;});
 fs.mkdirSync(stage,{recursive:true});
const report=read('93536-report.json'),profile=read('agent-identity.json');
if(profile.full_name!==report.presentation.agent.name||profile.brokerage!==report.presentation.agent.brokerage)throw Error('Approved review identity changed');
const agent={...report.presentation.agent,id:profile.id,slug:profile.id,siteUrl:profile.website||'',logoUrl:profile.logo_url||'',counties:[{name:report.presentation.county.replace(/ County$/,''),state:'CA',zips:[report.zip]}]};
const sections=report.pages.slice(2,-1).map(p=>{
 const b=report.narration.find(b=>b.pageNumber===p.pageNumber);
 if(p.role==='local_happenings')return {title:'Local happenings',headline:report.localHappenings.headline,text:report.localHappenings.body,sourceUrl:report.localHappenings.sourceUrl};
 return {title:b.takeaway,imageUrl:p.chartImageUrl,alt:neighborhoodLabel(report.zip,report.neighborhoodNames)+' · '+p.title,text:b.text};
});
const monthly={contentStandardVersion:report.contentStandardVersion,source:'GenerateZipScript',sourceKey:'private/reviews/content-standard/'+report.zip+'/narration.json',packageVersion:report.packageVersion,
 month:report.month,label:report.contentLabel,headline:report.title,tldr:report.tldr,so_what:report.so_what,neighborhoodNames:report.neighborhoodNames,preview:true,sections};
const post=reportPost(monthly,'1-long-form-agent.mp4');post.videoAgentId=agent.id;
const market={zip:report.zip,name:neighborhoodLabel(report.zip,report.neighborhoodNames),neighborhoodNames:report.neighborhoodNames,posts:[post]};
const css=fs.readFileSync(path.join(blog,'public/embed/report-kit/design.css'),'utf8');
// The preview keeps its existing article markup and styles. Add the same
// global header and signup used by the hosted blog, with submissions disabled.
for(const file of ['5-blog-agent.html','6-blog-no-agent.html']){
 const target=path.join(stage,file),html=providerInput(file);
 const bar='<div class="aa-design" data-aa-signup-bar>'+signup()+'</div>';
 const behavior=`const siteHeaderMarkup=${safeJson(siteHeaderMarkup)};(${mountSiteHeader.toString()})();const bar=document.querySelector('.aa-signup');new ResizeObserver(()=>document.documentElement.style.setProperty('--aa-signup-height',Math.ceil(bar.getBoundingClientRect().height)+'px')).observe(bar);document.addEventListener('submit',e=>e.preventDefault(),true);`;
 fs.writeFileSync(target,html.replace('</head>','<style>'+css+'</style></head>').replace('<body>','<body>'+siteHeaderMarkup+bar).replace('</body>','<script>'+behavior+'</script></body>'));
}
const disable='<script>document.addEventListener("submit",e=>e.preventDefault(),true);</script>';
const headerBehavior='<script>const siteHeaderMarkup='+safeJson(siteHeaderMarkup)+';('+mountSiteHeader.toString()+')();const bar=document.querySelector(".aa-signup");new ResizeObserver(()=>document.documentElement.style.setProperty("--aa-signup-height",Math.ceil(bar.getBoundingClientRect().height)+"px")).observe(bar);</script>';
let domain=domainPage({agent,hostname:'review-agent.invalid',zips:new Set([report.zip]),testOnly:true},{market,post,reportingMonth:report.month});
domain=inline(domain.replace('<link rel="stylesheet" href="/embed/report-kit/design.css">','<style>'+css+'</style>')
 .replace(/<script type="application\/json" id="aa-tenant-data">[\s\S]*?<\/script>/,'')
 .replace('<script type="module" src="/embed/tenant.js"></script>',disable+headerBehavior)
 .replaceAll('href="/"','href="10-subdomain.html"'));
fs.writeFileSync(path.join(stage,'10-subdomain.html'),domain);

// Real drop-in loader + real embed app. Only their network transport is replaced
// with private saved fixtures. No hosted blog page stands in for the embed.
const require=createRequire(new URL('./package.json',import.meta.url));
const esbuild=require('esbuild');
const appSource=fs.readFileSync(path.join(blog,'public/embed/app.js'),'utf8');
const importEnd=appSource.indexOf('\n');
if(!appSource.startsWith("import {initSurface} from './report-kit/controller.js';"))throw Error('Inspect changed embed entrypoint before building review');
const bundled=await esbuild.build({stdin:{contents:appSource.slice(0,importEnd)+'\n(async()=>{\n'+appSource.slice(importEnd+1)+'\n})();',resolveDir:path.join(blog,'public/embed'),sourcefile:'app.js'},bundle:true,write:false,format:'iife',platform:'browser',
 define:{'location.search':'globalThis.__AA_REVIEW_QUERY'},minify:false,tsconfigRaw:{}});
const app=bundled.outputFiles[0].text;
const loader=fs.readFileSync(path.join(blog,'public/embed.js'),'utf8');
const digest=text=>createHash('sha256').update(text).digest('hex');
const catalog={reportingMonth:report.month,markets:[market]},directory={agents:[agent],zips:{[report.zip]:agent.slug}},offered=[{zip:report.zip,name:market.name}];
const fixtures={catalog,directory,offered,market};
// srcdoc cannot rewrite a document pathname. Preserve the real controller's
// hash/state behavior while adapting only the private, single-file transport.
const localHistory=`const reviewReplaceState=history.replaceState.bind(history);history.replaceState=(state,title,url)=>{const value=String(url||'');const hash=value.includes('#')?value.slice(value.indexOf('#')):'';return reviewReplaceState(state,title,location.href.split('#')[0]+hash)};const initialReviewHash=decodeURIComponent('__REVIEW_HASH__');if(initialReviewHash)history.replaceState(null,'',initialReviewHash);`;
const setup=localHistory+`globalThis.__AA_REVIEW_QUERY='?agent=${encodeURIComponent(agent.id)}&parentOrigin='+encodeURIComponent('__REVIEW_ORIGIN__');const fixture=${safeJson(fixtures)};const media=${safeJson(media)};globalThis.fetch=async function(input,options){const request=typeof input==='string'?new Request(new URL(input,document.baseURI),options):input;const u=new URL(request.url);if(request.method!=='GET')return new Response(JSON.stringify({ok:true}),{headers:{'Content-Type':'application/json'}});const value=u.pathname.includes('seat-agents')?fixture.directory:u.pathname==='/market/reports.json'?fixture.catalog:u.pathname==='/embed/offered-zips.json'?fixture.offered:u.pathname.endsWith('/report-data.json')?fixture.market:null;if(!value)throw Error('Network disabled in private review');return new Response(JSON.stringify(value),{headers:{'Content-Type':'application/json'}})};new MutationObserver(()=>document.querySelectorAll('img').forEach(img=>{if(media[img.getAttribute('src')])img.src=media[img.getAttribute('src')]})).observe(document.documentElement,{childList:true,subtree:true});`;
const head='<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>'+esc(report.title)+'</title>';
const inner='<!doctype html><html><head>'+head+'<base href="__REVIEW_BASE__"><style>body{margin:0;background:#F5F6F7}</style><style>'+css+'</style></head><body><div id="app" class="aa-design"></div><script>'+setup.replace(/<\/script/gi,'<\\/script')+'</script><script>'+app.replace(/<\/script/gi,'<\\/script')+'</script></body></html>';
const reviewLoader=loader.replace("var origin = new URL(script && script.src || 'https://agentsautomated.com/embed.js', location.href).origin;","var origin=location.origin;var urlOrigin=origin==='null'?'https://review.invalid':origin;")
 .replace("new URL('/embed/', origin)","new URL('/embed/', urlOrigin)")
 .replace('frame.src = url.href;','frame.srcdoc=globalThis.__AA_REVIEW_HTML.replaceAll("__REVIEW_ORIGIN__",location.origin).replaceAll("__REVIEW_BASE__",location.href).replaceAll("__REVIEW_HASH__",encodeURIComponent(url.hash));')
 .replace(/}, origin\);/g,'}, origin === "null" ? "*" : origin);');
if(reviewLoader===loader||!reviewLoader.includes('frame.srcdoc='))throw Error('Drop-in loader transport shape changed; inspect before rendering');
const outer='<!doctype html><html lang="en"><head>'+head+'<style>body{margin:0;background:#F5F6F7;color:#373D3F;font-family:Arial,sans-serif}.sample-header{max-width:1056px;margin:auto;padding:32px;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}.sample-header a{color:inherit}#aa-reports{max-width:1200px;margin:auto}</style></head><body><header class="sample-header"><div><strong>'+esc(agent.name)+'</strong><br>'+esc(agent.brokerage)+'</div><a href="tel:'+esc(agent.phone.replace(/\D/g,''))+'">'+esc(agent.phone)+'</a></header><div id="aa-reports" data-agent="'+esc(agent.id)+'" data-actual-agent-embed data-embed-loader-sha="'+digest(loader)+'" data-embed-app-sha="'+digest(app)+'"></div><script>globalThis.__AA_REVIEW_HTML='+safeJson(inner)+';</script><script>'+reviewLoader.replace(/<\/script/gi,'<\\/script')+'</script></body></html>';
fs.writeFileSync(path.join(stage,'9-blog-embed.html'),outer);
fs.writeFileSync(path.join(work,'embed-source-receipt.json'),safeJson({loaderSha256:digest(loader),appSha256:digest(app),agentId:agent.id,actualDropInLoader:true,productionEmbedApp:true,networkTransport:'private local fixtures only'}));
console.log('PASS approved provider bodies, aa-blog subdomain and actual drop-in embed built locally');

await ownedSnapshots({blog,work,stage,read,reportPost,parseMonthlyReport,renderReport});
console.log('PASS aa-blog pages, real drop-in embed, feed routes and public function snapshots; no video renderer invoked');
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(error=>{console.error(error);process.exitCode=1;});
