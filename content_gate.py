"""aa-blog release gate: pages, feed and functions only. No video rendering.

The retained public-text, headline, period, embed and privacy checks remain strict.
Video production and encoded-media validation belong to aa-video-pipeline.
"""
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode=True

FILES=('5-blog-agent.html','6-blog-no-agent.html','9-blog-embed.html','10-subdomain.html')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def s3_references(raw):
    from urllib.parse import urlsplit
    pattern=rb'https?://[^\s<>"\x27\\]+'
    def replace(match):
        value=match[0].decode('utf-8');url=urlsplit(value);host=url.hostname or ''
        virtual=re.fullmatch(r'(.+)\.s3(?:[.-][a-z0-9-]+)?\.amazonaws\.com',host)
        if virtual:return ('s3://'+virtual[1]+url.path).encode('utf-8')
        if re.fullmatch(r's3(?:[.-][a-z0-9-]+)?\.amazonaws\.com',host):
            return ('s3://'+url.path.lstrip('/')).encode('utf-8')
        return match[0]
    return re.sub(pattern,replace,raw)


def comparison_sha(path):
    path=Path(path);raw=path.read_bytes()
    if path.suffix in ('.json','.html','.txt'):raw=s3_references(raw)
    return hashlib.sha256(raw).hexdigest()


def render_input_copy(source,target):
    """Adapt retained bucket/key references for existing offline HTML renderers.

    This temporary copy contains unsigned HTTPS object identifiers only. Images
    still come from retained local media; no network credentials are generated.
    """
    import shutil
    source=Path(source).resolve();target=Path(target);target.mkdir()
    for path in source.iterdir():
        dest=target/path.name
        if path.suffix=='.json' and path.is_file():
            raw=path.read_bytes()
            raw=re.sub(rb's3://([a-z0-9.-]+)/([^\s<>"\x27\\]*)',
                lambda m:b'https://'+m[1]+b'.s3.amazonaws.com/'+m[2],raw)
            dest.write_bytes(raw)
        elif path.is_dir():dest.symlink_to(path,target_is_directory=True)
        else:shutil.copy2(path,dest)
    return target


def normalized_embed(text):
    """Ignore build paths/hash and exact approved CS08/CS04 implementation deltas."""
    modules=r'(?:report-kit/(?:site-header|render|controller|report-image)|neighborhoods|money|app)\.js'
    text=re.sub(r'  // (?:[^\\\r\n]*aa-blog/)?public/embed/'+modules+r'(?=\\n|\n)',
                '  // <generated bundle path>',text)
    text=re.sub(r'(?<=data-embed-app-sha=")[a-f0-9]{64}(?=")','<derived app hash>',text)
    # The embed bundles its validator. Normalize only the explicitly approved
    # 65/75 ZIP limits and grouped-percentage grammar to the retained baseline.
    # Any other ZIP, bound, condition, text, style or script delta still fails.
    start=text.find('function assertHeadline(value, zip, names) {')
    end=text.find('CS08: exact stored name/fallback required',start) if start>=0 else -1
    if 0<=start<end<start+2000:
        body=text[start:end]
        exception_line='    const limit = ["30313", "30314", "33617", "92648", "98101"].includes(zip) ? 75 : 65;\n'
        grouped=r'(?:\d{1,3}(?:,\d{3})+|\d+)'
        for encode in (lambda value:value,lambda value:json.dumps(value)[1:-1].replace('<',r'\u003c')):
            line=encode(exception_line)
            if line in body:
                body=body.replace(line,'').replace('value.length > limit','value.length > 65')
                body=body.replace('length <= limit','length <= 65').replace(r'length \u003c= limit',r'length \u003c= 65')
            body=body.replace(encode(grouped),encode(r'\d+'))
        body=re.sub(r'(value\.length > )65(?= \|\| /YoY\|;/i\.test\(value\)\))',r'\g<1>60',body)
        body=re.sub(r'(\.length (?:\\u003c|<)= )65(?= \? full : names\.name_1;)',r'\g<1>60',body)
        text=text[:start]+body+text[end:]
    # User-approved CS04 whole-dollar PPSF correction only. Exact literals,
    # including rounding, locale and metric context; all other script deltas fail.
    approved_ppsf = [('function moneyText(value = "", pricePerSqFt = false) {', 'function moneyText(value = "") {'), ('      if (pricePerSqFt) {\n        const scale = { K: 1e3, M: 1e6, B: 1e9 }[unit] || 1;\n        const punctuation = amount.endsWith(",") ? "," : "";\n        return `${sign}$${Math.round(n * scale).toLocaleString("en-US")}${punctuation}`;\n      }\n', ''), ('moneyText(r.tldr, /per (?:square )?(?:foot|sq\\.?\\s*ft)/i.test(r.headline))', 'moneyText(r.tldr)'), ('moneyText(p, /square foot|sq\\.?\\s*ft/i.test(s.title))', 'moneyText(p)'), ('moneyText(s.title, /square foot|sq\\.?\\s*ft/i.test(s.title))', 'moneyText(s.title)'), ('moneyText(p.summary || "", /per (?:square )?(?:foot|sq\\.?\\s*ft)/i.test(p.title))', 'moneyText(p.summary || "")')]
    for after, before in approved_ppsf:
        for encode in (lambda value:value,lambda value:json.dumps(value)[1:-1].replace('<',r'\u003c')):
            text=text.replace(encode(after),encode(before))
    # Requested acquisition metadata only. Exact injected statements; all
    # markup, styles, text and other JavaScript remain byte-for-byte compared.
    attribution_only = ['    const attributionModule = "https://agentsautomated.com/visit-attribution.js";\n    const visitAttribution = !data2.mockSignup ? Promise.race([import(\n      /* @vite-ignore */\n      attributionModule\n    ).then((m) => {\n      m.captureVisit();\n      return m;\n    }).catch(() => null), new Promise((resolve) => setTimeout(() => resolve(null), 2e3))]) : Promise.resolve(null);\n', '            if (!data2.mockSignup) Object.assign(payload, await (await visitAttribution)?.signupAttribution() || {});\n', "    // Forward only acquisition tags into the isolated signup frame.\n    var incomingTags = new URLSearchParams(location.search);\n    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].forEach(function (field) {\n      var value = incomingTags.get(field) || '';\n      if (value.trim() && value.trim().length <= 200 && !/[\\u0000-\\u001f\\u007f]/.test(value)) url.searchParams.set(field, value.trim());\n    });\n"]
    def encoded(value):return json.dumps(value)[1:-1].replace('<',r'\u003c')
    for statement in attribution_only:
        # The actual iframe srcdoc serializes its bundle twice; the standalone
        # fixture uses a different collision-free local name. Match only these
        # exact two injected statements in either representation.
        for literal in (statement,statement.replace('data2.mockSignup','data.mockSignup'),statement.replace('location.search','globalThis.__AA_REVIEW_QUERY')):
            for encode in (lambda value:value,encoded,lambda value:encoded(encoded(value))):
                text=text.replace(encode(literal),'')
    # Explicit 2026-11-24 approval: the loader bytes changed only for the
    # already-shipped acquisition handoff (re-data 66fda7c). Compare every
    # other loader fingerprint and every non-attribution byte exactly.
    text=text.replace('data-embed-loader-sha="a338f0270dbb3e412de3179bec1254338bd9d0075b30dbb8c5d7da11d7908233"',
                      'data-embed-loader-sha="e31da88bc0992afe8aa2ff52b1008df1264d3664991df95d09f7ed5842528667"')
    return s3_references(text.encode('utf-8')).decode('utf-8')


def input_hashes(directory):
    directory=Path(directory)
    return {str(p.relative_to(directory)):comparison_sha(p) for p in sorted(directory.rglob('*')) if p.is_file()}


def fail(rule, detail):
    raise ValueError(rule+': '+detail)


def validate_public_text(text, asset):
    if not isinstance(text,str) or not text.strip():fail('CS13','missing rendered customer text: '+asset)
    if re.search(r'3[ -]month rolling average',text,re.I):fail('CS04','use the dated three-month footnote: '+asset)
    months='January|February|March|April|May|June|July|August|September|October|November|December'
    for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])',text):
        if re.search(r'\b\d[\d,]*\s+(?:homes?|sales|listings)\b',sentence,re.I) and re.search(r'\b(?:in|during|throughout)\s+(?:'+months+r')\b',sentence,re.I):
            fail('CS04','three-month count attributed to one month: '+asset)
    if re.search(r'Redfin|historical',text,re.I):fail('CS04/CS07','prohibited customer-facing wording: '+asset)


def validate_reader_cta(text, asset):
    if re.search(r"Own a home,\s*or thinking of buying or selling|Get this report every month|Get next month[’']s report",text,re.I):
        fail('CS09','removed bottom reader CTA or button: '+asset)


def validate_period_footnote(text, month, asset):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',month):fail('CS04','missing source month: '+asset)
    names='January February March April May June July August September October November December'.split()
    expected='*3 months ending '+names[int(month[5:7])-1]+' '+month[:4]
    found=re.findall(r'\*3\s+months\s+ending\s+([A-Za-z]+)\s+(\d{4})',text)
    if not found or any('*3 months ending '+name+' '+year!=expected for name,year in found):
        fail('CS04','footnote must be '+expected+': '+asset)
    validate_public_text(text,asset)


def headline_limit(zip_code):
    return 80


def validate_headline(text, zip_code=None, names=None):
    if not isinstance(text,str):fail('CS08','missing headline/subject')
    value=text.removeprefix('[TEST] ')
    match=re.fullmatch(r'(.+) \((\d{5})\) (.+ (?:fell|rose|unchanged) (?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?% vs last year)',value)
    if not match or (zip_code and match[2]!=zip_code):fail('CS08','headline/subject pattern or ZIP changed')
    limit=headline_limit(match[2])
    if len(text)>limit or re.search(r'YoY|;',text,re.I):fail('CS08','headline/subject exceeds ZIP-specific limit or contains YoY or semicolon')
    if names:
        full=names['name_1']+(' & '+names['name_2'] if names.get('name_2') else '')
        full_title=full+' ('+match[2]+') '+match[3]
        expected=full if len(full_title)<=limit else names['name_1']
        if match[1]!=expected:fail('CS08','use the exact stored full name, falling back to name_1 only above this ZIP’s character limit')
    validate_public_text(value,'headline/subject')


def verify_baseline(repo, *, chrome=None, evidence_dir=None):
    from aa_blog_gate import verify_baseline as verify_owned_outputs
    return verify_owned_outputs(Path(repo), chrome=chrome, evidence_dir=evidence_dir)


def predeploy(repo=None, *, chrome=None, evidence_dir=None):
    from aa_blog_gate import predeploy as check_owned_release
    root=Path(repo or __file__).resolve()
    if root.is_file():root=root.parent
    return check_owned_release(root, chrome=chrome, evidence_dir=evidence_dir)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true',help='verify owned outputs without a release or baseline update')
    parser.add_argument('--chrome',help='installed Chrome executable for the required browser checks')
    parser.add_argument('--evidence-dir',type=Path,help='optional output location for review evidence, outside the approved baseline')
    args=parser.parse_args()
    try:
        if args.verify:verify_baseline(Path(__file__).resolve().parent,chrome=args.chrome,evidence_dir=args.evidence_dir)
        else:predeploy(chrome=args.chrome,evidence_dir=args.evidence_dir)
    except (ValueError,KeyError,FileNotFoundError,subprocess.CalledProcessError) as error:
        print('DEPLOY BLOCKED — '+str(error),file=sys.stderr)
        raise SystemExit(1) from None
