/* Actual aa-blog browser layout/scroll/embed checks; video encoding is not owned here. */
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const args=process.argv.slice(2),arg=name=>args[args.indexOf(name)+1];
const base=arg('--url'),work=path.resolve(arg('--work'));
const chrome=args.includes('--chrome')?arg('--chrome'):undefined;
const files=['5-blog-agent.html','6-blog-no-agent.html','9-blog-embed.html','10-subdomain.html'];
if(!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(base))throw Error('Browser QA only accepts the local review server');
(async()=>{
 const browser=await chromium.launch({executablePath:chrome,headless:true,args:['--disable-threaded-scrolling']});
 const page=await browser.newPage({deviceScaleFactor:1});
 const results=[];let actualEmbed=false;
 try{
  for(const width of [1440,390]){
   await page.setViewportSize({width,height:1200});
   for(const file of files){
    await page.goto(base+file,{timeout:30000,waitUntil:'domcontentloaded'});
    await page.evaluate(async()=>{
     for(let i=0;i<100;i++){
      const frame=document.querySelector('iframe'),doc=frame?.contentDocument||document;
      if(doc.querySelector('[data-content-card]')){
       await doc.fonts.ready;
       await Promise.all([...doc.images].map(img=>img.decode().catch(()=>{})));
       return;
      }
      await new Promise(resolve=>setTimeout(resolve,100));
     }
     throw Error('Report/embed did not finish rendering');
    });
    const result=await page.evaluate(async()=>{
     const frame=document.querySelector('iframe'),doc=frame?.contentDocument||document;
     const view=doc.defaultView,card=doc.querySelector('[data-content-card]');
     const white=color=>color==='rgb(255, 255, 255)';
     const gray=color=>['rgb(245, 246, 247)','rgb(243, 244, 246)'].includes(color);
     let background=false;
     for(let node=card?.parentElement;node;node=node.parentElement)if(gray(view.getComputedStyle(node).backgroundColor))background=true;
     const cards=[...doc.querySelectorAll('[data-content-card]')];
     const sections=[...card.querySelectorAll('section,article,figure,.aa-profile')];
     const boxed=sections.filter(node=>{if(frame&&node.matches('.aa-signup'))return false;const css=view.getComputedStyle(node),r=node.getBoundingClientRect();return white(css.backgroundColor)&&parseFloat(css.borderRadius)>0&&r.width>100&&r.height>50;});
     const bar=doc.querySelector('.aa-signup'),header=doc.querySelector('.site-header'),position=bar?view.getComputedStyle(bar).position:'static';
     const physicalTop=node=>node?node.getBoundingClientRect().top+(frame?frame.getBoundingClientRect().top:0):null;
     window.scrollTo(0,0);await new Promise(resolve=>setTimeout(resolve,150));
     const before=physicalTop(bar),headerBefore=physicalTop(header);
     const startsBelow=!!bar&&!!header&&Math.abs(before-(headerBefore+header.getBoundingClientRect().height))<=3;
     const scrollable=document.documentElement.scrollHeight-window.innerHeight;
     window.scrollTo(0,Math.min(600,scrollable));
     await new Promise(resolve=>setTimeout(resolve,350));
     const after=physicalTop(bar),headerAfter=physicalTop(header);
     const requiresBar=!/email/.test(location.pathname);
     const expectedTop=header?Math.max(0,headerAfter+header.getBoundingClientRect().height):0;
     const stays=!!bar&&Math.abs(after-expectedTop)<=3;
     const headerScrolls=!!header&&scrollable>0&&headerAfter<headerBefore-Math.min(80,scrollable*.75)&&(scrollable<headerBefore+header.getBoundingClientRect().height||headerAfter+header.getBoundingClientRect().height<3);
     const scrolls=!bar||scrollable<100||after<before-80;
     const cardBox=card.getBoundingClientRect(),barBox=bar?.getBoundingClientRect();
     const signupInsideCard=!!bar&&card.contains(bar)&&barBox.left>=cardBox.left-2&&barBox.right<=cardBox.right+2&&barBox.bottom<=cardBox.bottom+2;
     const signupMatchesCardWidth=!!bar&&Math.abs(barBox.width-cardBox.width)<=2;
     const signupStaysAtCardTop=!!bar&&Math.abs(after-Math.max(0,physicalTop(card)))<=3;
     const embedHeaderAbsent=!header;
     window.scrollTo(0,0);
     const customerText=[doc.body.innerText,doc.title,...[...doc.querySelectorAll('meta[name="description"],meta[property^="og:"],meta[name^="twitter:"]')].map(n=>n.content),...[...doc.querySelectorAll('[alt],[aria-label]')].map(n=>(n.getAttribute('alt')||'')+' '+(n.getAttribute('aria-label')||''))].join('\n');
     if(/Redfin|historical/i.test(customerText))throw Error('CS04/CS07: prohibited rendered customer wording');
     if(/Own a home,\s*or thinking of buying or selling|Get this report every month|Get next month[’']s report/i.test(customerText))throw Error('CS09: removed reader CTA/button appeared');
     return {title:document.title,heading:doc.querySelector('h1')?.textContent||'',customerText,
      headlines:[doc.title,...(doc.querySelector('.aa-collection')?[]:[doc.querySelector('h1')?.textContent||''])],
      whiteCards:cards.filter(node=>white(view.getComputedStyle(node).backgroundColor)).length,
      boxedSections:boxed.length,grayBackground:background,
      fixedSignup:position==='fixed',stickySignup:position==='sticky',signupScrollsAway:scrolls,signupStaysAtTop:stays,headerScrollsAway:headerScrolls,signupStartsBelowHeader:startsBelow,signupTopBefore:before,signupTopAfter:after,headerTopAfter:headerAfter,requiresBar,embedHeaderAbsent,signupInsideCard,signupMatchesCardWidth,signupStaysAtCardTop,
      overflow:doc.documentElement.scrollWidth>doc.documentElement.clientWidth+2,
      brokenImages:[...doc.images].some(img=>!img.complete||img.naturalWidth===0),imageCount:doc.images.length,
      actualAgentEmbed:!!document.querySelector('[data-actual-agent-embed]')&&!!frame&&!!doc.querySelector('.aa-collection'),
      cardWidth:Math.round(card.getBoundingClientRect().width)};
    });
    if(file==='9-blog-embed.html'){
     if(!result.actualAgentEmbed)throw Error('CS10: actual agent collection embed required');actualEmbed=true;
     // Exercise the real drop-in controller, then verify the report view too.
     await page.evaluate(()=>{const d=document.querySelector('iframe').contentDocument,input=d.querySelector('#aa-search');input.value='93536';input.dispatchEvent(new Event('input',{bubbles:true}));d.querySelector('[data-option="93536"]').click();});
     await page.evaluate(async()=>{await new Promise(r=>setTimeout(r,200));if(!document.querySelector('iframe').contentDocument.querySelector('[data-remove="93536"]'))throw Error('Actual embed ZIP selection failed');});
     await page.evaluate(()=>document.querySelector('iframe').contentDocument.querySelector('[data-report]').click());
     await page.evaluate(async()=>{for(let i=0;i<100;i++){const d=document.querySelector('iframe').contentDocument;if(d.querySelector('.aa-report h1')){await Promise.all([...d.images].map(img=>img.decode().catch(()=>{})));return;}await new Promise(r=>setTimeout(r,100));}throw Error('Embed report navigation failed');});
     const detail=await page.evaluate(async()=>{window.scrollTo(0,600);await new Promise(resolve=>setTimeout(resolve,350));const iframe=document.querySelector('iframe'),d=document.querySelector('iframe').contentDocument,v=d.querySelector('video'),customerText=[d.body.innerText,d.title,...[...d.querySelectorAll('[alt],[aria-label]')].map(n=>(n.getAttribute('alt')||'')+' '+(n.getAttribute('aria-label')||''))].join('\n');if(/Redfin|historical/i.test(customerText))throw Error('CS04/CS07: prohibited embed report wording');if(/Own a home,\s*or thinking of buying or selling|Get this report every month|Get next month[’']s report/i.test(customerText))throw Error('CS09: removed embed reader CTA/button appeared');const top=iframe.getBoundingClientRect().top;const card=d.querySelector('[data-content-card]'),bar=d.querySelector('.aa-signup'),box=card.getBoundingClientRect(),b=bar.getBoundingClientRect(),signupTop=b.top+top;const embedHeaderAbsent=!d.querySelector('.site-header'),signupInsideCard=card.contains(bar)&&b.left>=box.left-2&&b.right<=box.right+2&&b.bottom<=box.bottom+2,signupMatchesCardWidth=Math.abs(b.width-box.width)<=2,signupStaysAtCardTop=Math.abs(signupTop-Math.max(0,box.top+top))<=3;if(!embedHeaderAbsent||!signupInsideCard||!signupMatchesCardWidth||!signupStaysAtCardTop)throw Error('CS10: embed report signup must stay inside its card without a global header');window.scrollTo(0,0);return {embedHeaderAbsent,signupInsideCard,signupMatchesCardWidth,signupStaysAtCardTop,signupTop,heading:d.querySelector('h1').textContent,customerText,whiteCards:d.querySelectorAll('[data-content-card]').length,video:!!v,brokenImages:[...d.images].some(i=>!i.complete||!i.naturalWidth)};});
     if(!/93536/.test(detail.heading)||detail.whiteCards!==1||!detail.video||detail.brokenImages)throw Error('CS10: real embed report failed');
     result.embedReport=detail;
    }
    if(result.whiteCards!==1||result.boxedSections!==0||!result.grayBackground||(result.requiresBar&&(file==='9-blog-embed.html'?(!result.embedHeaderAbsent||!result.signupInsideCard||!result.signupMatchesCardWidth||!result.signupStaysAtCardTop):(!result.signupStaysAtTop||!result.headerScrollsAway||!result.signupStartsBelowHeader)))||result.overflow||result.brokenImages||result.imageCount<1)throw Error('CS10: '+file+' at '+width+'px: '+JSON.stringify(result));
    fs.writeFileSync(path.join(work,file+'.'+width+'.png'),await page.screenshot({type:'png',fullPage:false}));
    results.push({file,viewport:width,...result});console.log('PASS '+file+' '+width+'px: one card, images, overflow and scrolling');
   }
  }
  // The embedded link is our output. The provider's video frames/audio are not.
  for(const file of ['9-blog-embed.html','10-subdomain.html']){
   await page.goto(base+file,{timeout:30000,waitUntil:'domcontentloaded'});
   if(file==='9-blog-embed.html')await page.evaluate(async()=>{for(let i=0;i<100;i++){const d=document.querySelector('iframe')?.contentDocument;if(d?.querySelector('[data-report]')){d.querySelector('[data-report]').click();return;}await new Promise(r=>setTimeout(r,100));}throw Error('Embed load failed');});
   const source=await page.evaluate(async()=>{for(let i=0;i<100;i++){const d=document.querySelector('iframe')?.contentDocument||document,v=d.querySelector('video');if(v)return v.getAttribute('src');await new Promise(r=>setTimeout(r,100));}throw Error('Missing long-form embed link');});
   if(source!=='1-long-form-agent.mp4')throw Error('CS10: wrong video link in '+file);
  }
 }finally{await browser.close();}
 fs.writeFileSync(path.join(work,'browser-qa.json'),JSON.stringify({browser:results,actualAgentEmbed:actualEmbed},null,2)+'\n');
})().catch(error=>{console.error(error.message);process.exitCode=1;});
