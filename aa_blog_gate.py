"""Read-only release validation for aa-blog-owned pages, feed and functions."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

import content_gate as rules

HTML_FILES=('5-blog-agent.html','6-blog-no-agent.html','9-blog-embed.html','10-subdomain.html')
JSON_FILES=('feed.json','report-adapter.json','functions.json')
OUTPUT_FILES=HTML_FILES+JSON_FILES
INPUT_FILES=('93536-report.json','90004-report.json','html-media.json','agent-identity.json')


def read(path):
    return json.loads(Path(path).read_text())


def source_fingerprints(repo):
    repo=Path(repo)
    paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=repo).decode().split('\0')
    result={}
    for name in sorted(set(paths)):
        path=repo/name
        owned=name.startswith(('src/','public/','netlify/','scripts/content-gate/')) or name in ('content_gate.py','aa_blog_gate.py','CONTENT_STANDARD.md','package.json','package-lock.json','netlify.toml','astro.config.mjs','tsconfig.json')
        if owned and path.is_file() and not name.endswith(('.mp4','.mov','.wav','.mp3')):
            result[name]=rules.sha(path)
    return result


def validate_approval(approved):
    if approved.get('schemaVersion')!=1 or approved.get('scope')!=['pages','feed','functions']:
        rules.fail('CS14','aa-blog-owned baseline missing or wrong scope')
    if approved.get('approvalStatus')!='user-approved' or approved.get('approval',{}).get('explicitUserApproval') is not True:
        rules.fail('CS14','explicit approval of aa-blog outputs is required')
    if set(approved.get('outputs',{}))!=set(OUTPUT_FILES):
        rules.fail('CS14','all owned page, feed and function references are required')


def validate_layout(rows):
    if {(r.get('file'),r.get('viewport')) for r in rows}!={(f,w) for f in HTML_FILES for w in (1440,390)} or len(rows)!=8:
        rules.fail('CS13','all four owned HTML surfaces must be checked at desktop and mobile widths')
    for result in rows:
        name=result['file'];rules.validate_public_text(result.get('customerText',''),name);rules.validate_reader_cta(result.get('customerText',''),name)
        for text in result.get('headlines',[]):rules.validate_headline(text)
        if result.get('whiteCards')!=1 or result.get('boxedSections')!=0 or result.get('grayBackground') is not True:
            rules.fail('CS10','one white content card on gray is required: '+name)
        if result.get('overflow') or result.get('brokenImages') or result.get('imageCount',0)<1:
            rules.fail('CS10','broken images or overflowing layout: '+name)
        if name=='9-blog-embed.html':
            detail=result.get('embedReport')
            if result.get('actualAgentEmbed') is not True or not isinstance(detail,dict):rules.fail('CS10','real drop-in embed collection and report navigation required')
            for view in (result,detail):
                if any(view.get(k) is not True for k in ('embedHeaderAbsent','signupInsideCard','signupMatchesCardWidth','signupStaysAtCardTop')):
                    rules.fail('CS10','embed signup must remain inside its card at card width')
            if detail.get('whiteCards')!=1 or detail.get('video') is not True or detail.get('brokenImages'):
                rules.fail('CS10','embedded report card, long-form link and images are required')
            rules.validate_headline(detail.get('heading',''));rules.validate_public_text(detail.get('customerText',''),'embed report');rules.validate_reader_cta(detail.get('customerText',''),'embed report')
        elif any(result.get(k) is not True for k in ('signupStaysAtTop','headerScrollsAway','signupStartsBelowHeader')):
            rules.fail('CS10','header must scroll away while signup stays at the viewport top: '+name)


def validate_feed(feed,reports):
    catalog=feed.get('catalog',{})
    if catalog.get('status')!=200 or catalog.get('headers',{}).get('access-control-allow-origin')!='*':rules.fail('CS13','public catalog response missing')
    body=catalog.get('body',{})
    if body.get('reportingMonth')!=reports['93536']['month'] or len(body.get('markets',[]))!=2:rules.fail('CS04','feed report month or fixture markets changed')
    for market in body['markets']:
        zip_code=market.get('zip');report=reports.get(zip_code)
        if not report or market.get('url')!='https://agentsautomated.com/market/'+zip_code or len(market.get('posts',[]))!=1:
            rules.fail('CS10','feed ZIP, URL or posts changed')
        post=market['posts'][0];rules.validate_headline(post.get('title'),zip_code,report['neighborhoodNames']);rules.validate_public_text(post.get('summary',''),'feed summary')
        if post['title']!=report['title'] or post['summary']!=report['tldr'] or post.get('month')!=report['month'] or post.get('date')!=report['month']+'-01':rules.fail('CS01/CS04','feed title, summary or source date differs from the registered report')
        role=report.get('selectedHeadlineRole');page=next((p for p in report['pages'] if p['role']==role),None)
        if not page or len(post.get('slideImages',[]))!=1 or rules.s3_references(post['slideImages'][0].encode())!=rules.s3_references(page['chartImageUrl'].encode()):rules.fail('CS01','feed preview chart must match the selected headline statistic')
        if post.get('source')!='GenerateZipScript':rules.fail('CS01','registered report source required')
    details=feed.get('report',[])
    if len(details)!=2 or any(r.get('status')!=200 or r.get('headers',{}).get('access-control-allow-origin')!='*' for r in details):rules.fail('CS13','public per-ZIP report responses missing')
    for response in details:
        report=reports.get(response.get('body',{}).get('zip'))
        if not report or len(response['body'].get('posts',[]))!=1:rules.fail('CS01','report feed fixture identity changed')
        post=response['body']['posts'][0]
        if post.get('month')!=report['month'] or post.get('title')!=report['title']:rules.fail('CS01','full report feed differs from the registered facts')
        metrics=post.get('metrics',{})
        if set(metrics)!={'medianPrice','yoyChange','inventory','daysOnMarket','newListings','pricePerSqft'} or any(v is not None for v in metrics.values()):rules.fail('CS01','unavailable fixture metrics must remain explicit nulls')


def validate_functions(functions):
    if set(functions)!={'none','county','zip','priority','method','unavailable'}:rules.fail('CS13','public function ownership and failure fixtures are required')
    fields={'id','slug','name','tier','brokerage','cta_type','cta_label','cta_value','logoUrl','photoUrl','siteUrl','phone','city','state','ctaUrl','license','email','counties'}
    for name,result in functions.items():
        expected=405 if name=='method' else 503 if name=='unavailable' else 200
        if result.get('status')!=expected or result.get('headers',{}).get('cache-control')!='no-store' or result.get('headers',{}).get('access-control-allow-origin')!='*':rules.fail('CS13','function status, privacy or cache contract changed: '+name)
        if expected!=200:continue
        directory=result.get('body',{})
        if set(directory)!={'agents','zips'}:rules.fail('CS13','only the public agent directory may be returned')
        for agent in directory['agents']:
            if set(agent)!=fields or agent['email']!='' or agent['license']!='':rules.fail('CS13','private or unknown agent fields leaked')
        slugs={a['slug'] for a in directory['agents']}
        if any(not re.fullmatch(r'\d{5}',z) or slug not in slugs for z,slug in directory['zips'].items()):rules.fail('CS02','invalid ZIP-to-agent mapping')
    if functions['none']['body']!={'agents':[],'zips':{}}:rules.fail('CS09','unowned ZIPs must not acquire an agent')
    if set(functions['county']['body']['zips'])!={'93536','90004'} or set(functions['zip']['body']['zips'])!={'93536'}:rules.fail('CS09','county fallback or ZIP-only ownership changed')
    priority=functions['priority']['body']['zips']
    if priority.get('93536')==priority.get('90004') or len(priority)!=2:rules.fail('CS09','ZIP owner must override the county seat')
    if 'private-input-only' in json.dumps(functions) or 'gate-only-secret' in json.dumps(functions):rules.fail('CS13','private function data leaked')


def compare_owned_outputs(approved,current):
    validate_approval(approved);validate_layout(current.get('browser',[]))
    if current.get('actualAgentEmbed') is not True:rules.fail('CS10','actual agent embed required')
    if current.get('browser')!=approved.get('layout'):rules.fail('CS14','unapproved aa-blog text, layout, images or scrolling change')
    if set(current.get('files',{}))!=set(OUTPUT_FILES):rules.fail('CS13','owned output evidence is incomplete')
    for name in OUTPUT_FILES:
        actual=current['normalizedEmbedSha256'] if name=='9-blog-embed.html' else current['files'][name]
        expected=approved['normalizedEmbedSha256'] if name=='9-blog-embed.html' else approved['outputs'][name]['sha256']
        if actual!=expected:rules.fail('CS14','unapproved aa-blog output change: '+name)


class ReviewServer(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):self.send_error(405,'Private review: writes are disabled')
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin','*');super().end_headers()


def verify_baseline(repo,*,chrome=None,evidence_dir=None):
    repo=Path(repo).resolve();base=repo/'approved-content-baseline/aa-blog';manifest=base/'manifest.json'
    if not manifest.is_file():rules.fail('CS14','approved aa-blog-owned baseline missing')
    approved=read(manifest);validate_approval(approved)
    for relative,expected in approved.get('inputFiles',{}).items():
        path=repo/relative
        if not path.is_file() or rules.comparison_sha(path)!=expected:rules.fail('CS14','approved aa-blog input missing or changed: '+relative)
    required={'approved-content-baseline/render-inputs/'+n for n in INPUT_FILES}|{'approved-content-baseline/'+n for n in HTML_FILES}|{'approved-content-baseline/aa-blog/provider-chrome.json'}
    if set(approved.get('inputFiles',{}))!=required:rules.fail('CS14','owned registered input evidence is incomplete')
    for name,row in approved['outputs'].items():
        expected_reference='approved-content-baseline/'+('aa-blog/' if name in JSON_FILES else '')+name
        if name=='9-blog-embed.html' and (base/name).is_file():expected_reference='approved-content-baseline/aa-blog/'+name
        if row.get('reference')!=expected_reference:rules.fail('CS14','unexpected approved output reference: '+name)
        path=repo/row['reference']
        if not path.is_file() or rules.sha(path)!=row['sha256']:rules.fail('CS14','approved owned output missing or changed: '+name)
    if approved['approval'].get('auditFile')!='approval.json':rules.fail('CS14','unexpected approval evidence reference')
    audit=base/'approval.json'
    if not audit.is_file() or rules.sha(audit)!=approved['approval']['auditSha256']:rules.fail('CS14','owned-output approval provenance changed')
    before=source_fingerprints(repo)
    if before!=approved.get('sourceFingerprints'):rules.fail('CS14','aa-blog source changed; review and explicit approval required')
    node_tools=repo/'scripts/content-gate'
    for name,version in read(node_tools/'package.json')['dependencies'].items():
        package=node_tools/'node_modules'/name/'package.json'
        if not package.is_file() or read(package).get('version')!=version:rules.fail('CS13','install pinned gate tools: npm ci --prefix scripts/content-gate --ignore-scripts')
    chrome=chrome or os.environ.get('CHROME_PATH') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if not Path(chrome).is_file():rules.fail('CS13','Chrome is required for owned browser checks; set CHROME_PATH')
    validators=node_tools/'validators';sys.path.insert(0,str(validators))
    from content_structure import html_body
    from natural_narration import assert_report
    with tempfile.TemporaryDirectory(prefix='aa-blog-content-gate-') as temporary:
        work=Path(temporary);inputs=work/'inputs';output=work/'rendered';inputs.mkdir()
        for name in INPUT_FILES:
            raw=(repo/'approved-content-baseline/render-inputs'/name).read_bytes()
            raw=re.sub(rb's3://([a-z0-9.-]+)/([^\s<>"\x27\\]*)',lambda m:b'https://'+m[1]+b'.s3.amazonaws.com/'+m[2],raw)
            (inputs/name).write_bytes(raw)
        subprocess.run(['node','--import',str(node_tools/'load-dependencies.mjs'),str(node_tools/'render.mjs'),'--work',str(inputs),'--output',str(output)],cwd=repo,check=True)
        reports={z:read(inputs/(z+'-report.json')) for z in ('93536','90004')}
        for z,name in [('93536','5-blog-agent.html'),('90004','6-blog-no-agent.html')]:
            report=reports[z];assert_report(report);html_body((output/name).read_text(),report,'blog')
            rules.validate_headline(report['title'],z,report['neighborhoodNames']);rules.validate_period_footnote((output/name).read_text(),report['month'],name)
        validate_feed(read(output/'feed.json'),reports);validate_functions(read(output/'functions.json'))
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(ReviewServer,directory=str(output)))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:subprocess.run(['node',str(node_tools/'browser.cjs'),'--work',str(inputs),'--url','http://127.0.0.1:'+str(server.server_port)+'/','--chrome',str(chrome)],cwd=repo,check=True)
        finally:server.shutdown();server.server_close()
        qa=read(inputs/'browser-qa.json')
        current={**qa,'files':{name:rules.sha(output/name) for name in OUTPUT_FILES},'normalizedEmbedSha256':hashlib.sha256(rules.normalized_embed((output/'9-blog-embed.html').read_text()).encode()).hexdigest(),'sourceFingerprints':before,'scope':['pages','feed','functions']}
        if source_fingerprints(repo)!=before:rules.fail('CS14','aa-blog source changed during verification')
        if evidence_dir is not None:
            target=Path(evidence_dir).resolve()
            if target.is_relative_to((repo/'approved-content-baseline').resolve()):rules.fail('CS14','gate evidence cannot modify an approved baseline')
            target.mkdir(parents=True,exist_ok=True);shutil.copytree(output,target/'rendered',dirs_exist_ok=True);shutil.copytree(inputs,target/'evidence',dirs_exist_ok=True);(target/'candidate-contract.json').write_text(json.dumps(current,indent=2)+'\n')
        compare_owned_outputs(approved,current)
        if evidence_dir is not None:(target/'verified-contract.json').write_text(json.dumps(current,indent=2)+'\n')
    print('PASS aa-blog gate: approved pages/embed, feed and public function outputs; factual/CTA/date checks; desktop/mobile layout; no video rendering')
    return current


def predeploy(repo,*,chrome=None,evidence_dir=None):
    repo=Path(repo).resolve()
    if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip():rules.fail('CS13','commit and push aa-blog before deploying')
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();branch=subprocess.check_output(['git','branch','--show-current'],cwd=repo,text=True).strip()
    remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/'+branch],cwd=repo,text=True).split()
    if not remote or remote[0]!=head:rules.fail('CS13','aa-blog commit is not pushed')
    return verify_baseline(repo,chrome=chrome,evidence_dir=evidence_dir)
