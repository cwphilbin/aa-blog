import test from 'node:test';
import assert from 'node:assert/strict';
import { projectSeats, loadSeatDirectory, safeUrl } from '../src/server/seat-directory.mjs';
import { agentSchema, openingSentence } from '../src/lib/seat-agents.ts';
const county={id:'county-1',county:'Los Angeles',state:'CA',slug:'los-angeles-ca',is_sellable:true,seat_agent_id:'agent-123',subscription_status:'active'};
const profile={id:'agent-123',full_name:'Avery Example',brokerage:'Example Realty',headshot_url:'https://example.com/photo.jpg',website:'https://example.com',phone:'555-0100',email:'private@example.com',stripe_customer_id:'private-customer'};
const links=[{zip:'93536',county_id:'county-1'},{zip:'85032',county_id:'other'}];
test('current county seat overrides snapshots; canceled and unassigned seats cannot brand pages',()=>{
 const directory=projectSeats([county],[profile],links);assert.equal(directory.zips['93536'],'avery-example-agent-12');assert.equal(directory.zips['85032'],undefined);
 for(const change of [{subscription_status:'canceled'},{seat_agent_id:null},{is_sellable:false}])assert.equal(projectSeats([{...county,...change}],[profile],links).agents.length,0);
 assert.throws(()=>projectSeats([county],[],links),/no public agent/);
 assert(!JSON.stringify(directory).includes('private@'));assert(!JSON.stringify(directory).includes('private-customer'));
});
test('schema uses matching agent identity, public website and county geography',()=>{
 const agent=projectSeats([county],[profile],links).agents[0];const schema=agentSchema(agent);
 assert.equal(schema['@type'],'RealEstateAgent');assert.equal(schema.worksFor.name,'Example Realty');assert.equal(schema.sameAs[0],'https://example.com/');assert.equal(schema.areaServed[0].name,'Los Angeles County, CA');assert(schema.url.endsWith('/agents/'+agent.slug));assert.equal(schema.image,profile.headshot_url);
});
test('opening repeats existing headline figures; null figures never become zero',()=>{
 const agent=projectSeats([county],[profile],links).agents[0];
 const sentence=openingSentence(agent,{title:'Active listings: 155 in ZIP 93536'} as any);assert(sentence.includes('Avery Example'));assert(sentence.includes('155'));assert(!sentence.includes('0%'));
});
test('unsafe branding URLs are removed',()=>{for(const url of ['javascript:alert(1)','data:text/html,x','https://user:pass@example.com'])assert.equal(safeUrl(url),'');});
test('lookup failure fails build rather than publishing a false open county',async()=>{
 await assert.rejects(()=>loadSeatDirectory({SUPABASE_URL:'https://example.com',AA_SUPABASE_SECRET_KEY:'test-only'},async()=>new Response('',{status:503})),/lookup failed/);
});
const zipProfile={...profile,id:'zip-agent-456',full_name:'Jordan Example'};
test('ZIP owner takes priority, then county seat, then no agent, with leading zeros preserved',()=>{
 const countyLinks=[...links,{zip:'01431',county_id:county.id},{zip:'01432',county_id:county.id}];
 const directory=projectSeats([county],[profile,zipProfile],countyLinks,[{zip:'01431',county_id:county.id,agent_id:zipProfile.id}]);
 const owner=directory.agents.find(a=>a.id===zipProfile.id)!;
 const seat=directory.agents.find(a=>a.id===profile.id)!;
 assert.equal(directory.zips['01431'],owner.slug);assert.equal(directory.zips['01432'],seat.slug);assert.equal(directory.zips['85032'],undefined);
 assert.deepEqual(owner.counties[0].zips,['01431']);assert(!seat.counties[0].zips.includes('01431'));
 assert(!JSON.stringify(directory).includes('private@'));assert(!JSON.stringify(directory).includes('private-customer'));
});
test('ZIP-only owners retain the existing public branding fields and owned ZIP geography',()=>{
 const owners=['01432','01431'].map(zip=>({zip,county_id:county.id,agent_id:zipProfile.id}));
 const directory=projectSeats([{...county,seat_agent_id:null}],[zipProfile],[],owners);
 assert.equal(directory.agents.length,1);const agent=directory.agents[0];
 assert.deepEqual(agent.counties,[{slug:county.slug,name:county.county,state:county.state,zips:['01431','01432']}]);
 assert.equal(agent.name,zipProfile.full_name);assert.equal(agent.photoUrl,zipProfile.headshot_url);assert.equal(agent.phone,zipProfile.phone);
 assert.equal(directory.zips['01431'],agent.slug);assert.equal(directory.zips['93536'],undefined);
 assert.throws(()=>projectSeats([{...county,seat_agent_id:null}],[],[],owners),/ZIP owner has no public agent/);
 assert.throws(()=>projectSeats([],[],[],owners),/ZIP owner has no county/);
});
test('ZIP and county ownership by the same agent reuse a single unchanged profile',()=>{
 const old=projectSeats([county],[profile],links);
 assert.deepEqual(projectSeats([county],[profile],links,[{zip:'93536',county_id:county.id,agent_id:profile.id}]),old);
});
test('loader resolves ZIP-only ownership through the service-side ownership view without exposing private fields',async()=>{
 const calls:URL[]=[];
 const request=async(input:string,init:any)=>{
  const url=new URL(input);calls.push(url);assert.equal(init.headers.apikey,'test-only');
  const table=url.pathname.split('/').at(-1);
  if(table==='counties')return Response.json([{...county,seat_agent_id:null}]);
  if(table==='zip_seat_profiles'){
   assert.equal(url.searchParams.get('select'),'zip,county_id,agent_id');assert.equal(url.searchParams.get('order'),'zip');
   return Response.json([{zip:'01431',county_id:county.id,agent_id:zipProfile.id}]);
  }
  if(table==='agents'){
   assert.equal(url.searchParams.get('id'),`in.(${zipProfile.id})`);
   assert(!url.searchParams.get('select')!.includes('email'));return Response.json([zipProfile]);
  }
  if(table==='zip_counties')return Response.json(links);
  throw Error('Unexpected table '+table);
 };
 const directory=await loadSeatDirectory({SUPABASE_URL:'https://example.com',AA_SUPABASE_SECRET_KEY:'test-only'},request);
 assert.equal(directory.agents[0].id,zipProfile.id);assert.equal(directory.zips['01431'],directory.agents[0].slug);
 assert(calls.some(u=>u.pathname.endsWith('/zip_seat_profiles')));assert(!JSON.stringify(directory).includes('test-only'));
});
test('ownership lookup errors fail closed even when a county fallback exists',async()=>{
 await assert.rejects(()=>loadSeatDirectory({SUPABASE_URL:'https://example.com',AA_SUPABASE_SECRET_KEY:'test-only'},async input=>new URL(input).pathname.endsWith('/counties')?Response.json([county]):new Response('',{status:503})),/zip_seat_profiles/);
});
test('ownership pagination uses ZIP order and includes later pages',async()=>{
 const offsets:string[]=[];const owners=Array.from({length:1000},(_,i)=>({zip:String(i).padStart(5,'0'),county_id:county.id,agent_id:zipProfile.id}));
 const directory=await loadSeatDirectory({SUPABASE_URL:'https://example.com',AA_SUPABASE_SECRET_KEY:'test-only'},async input=>{
  const url=new URL(input),table=url.pathname.split('/').at(-1);
  if(table==='counties')return Response.json([{...county,seat_agent_id:null}]);
  if(table==='zip_seat_profiles'){offsets.push(url.searchParams.get('offset')!);return Response.json(url.searchParams.get('offset')==='0'?owners:[{zip:'01431',county_id:county.id,agent_id:zipProfile.id}]);}
  if(table==='agents')return Response.json([zipProfile]);
  if(table==='zip_counties')return Response.json([]);
  throw Error('Unexpected lookup');
 });
 assert.deepEqual(offsets,['0','1000']);assert.equal(Object.keys(directory.zips).length,1001);assert.equal(directory.zips['01431'],directory.agents[0].slug);
});
