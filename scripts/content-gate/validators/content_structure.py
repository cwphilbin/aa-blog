"""Read-only aa-blog factual/HTML checks; retained unchanged from the approved rules.
No writer, TTS, video renderer, or media validation is included.
"""
from html.parser import HTMLParser


import re


GREETING = re.compile(r'^\s*(?:hello\b|hi\b|hey\b|welcome\b|good (?:morning|afternoon|evening)\b|thanks for (?:joining|watching)\b)', re.I)


AUDIENCE = re.compile(r'\b(?:buyers?|sellers?|homeowners?|you|your)\b', re.I)


MEANING = re.compile(r'\b(?:compar\w*|budget\w*|negotiat\w*|plan\w*|review\w*|choos\w*|choice\w*|selection|options|weigh\w*|judg\w*|test\w*|offer\w*|reference|decid\w*|decis\w*|adjust\w*|prepar\w*|allow\w*|room|competitive|competition|pay\w*|afford\w*)\b', re.I)


def no_greeting(text):
    if GREETING.search(text):
        raise ValueError('CS07: greeting or preamble: '+repr(text))


def takeaway(text, role):
    # CS07 explicitly defines the verified nonnumeric asking-mix observation
    # itself as its takeaway. It is not an ordinary numeric stat paragraph.
    if role == 'asking_mix':
        return
    for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])', text):
        if AUDIENCE.search(sentence) and MEANING.search(sentence):
            return
    raise ValueError('CS07: '+role+' needs a grounded buyer/seller takeaway: '+repr(text))


def stat(text, role, data):
    from natural_narration import validate_chart
    no_greeting(text)
    validate_chart(text, role, data)
    takeaway(text, role)
    # The final-asking gap is the approved exception: no YoY claim is required.
    if role != 'sale_to_list' and not re.search(r'last year|year ago|year.over.year', text, re.I):
        raise ValueError('CS07: '+role+' needs its change versus last year: '+repr(text))


class Node:
    def __init__(self, tag='', attrs=(), parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def text(self):
        if self.tag in ('script', 'style', 'template', 'head'):
            return ''
        return ' '.join(''.join(c if isinstance(c, str) else c.text()+' ' for c in self.children).split())

    def nodes(self, tag):
        for child in self.children:
            if isinstance(child, Node):
                if child.tag == tag:
                    yield child
                yield from child.nodes(tag)


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = self.current = Node()
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in ('area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'):
            self.current = node

    def handle_endtag(self, tag):
        node = self.current
        while node.parent is not None:
            if node.tag == tag:
                self.current = node.parent
                return
            node = node.parent

    def handle_data(self, text):
        self.current.children.append(text)


def content_scope(document):
    cards = [n for n in document.root.nodes('main') if 'data-content-card' in n.attrs]
    return cards[0] if cards else next(document.root.nodes('body'), document.root)


def html_sections(html):
    from redfin_facts import HEADINGS
    document = Document(html)
    headings = {v:k for k,v in HEADINGS.items()}
    result = []
    for heading in content_scope(document).nodes('h2'):
        role = headings.get(heading.text())
        if not role:
            continue
        paragraphs = []
        for node in heading.parent.children[heading.parent.children.index(heading)+1:]:
            if not isinstance(node, Node):
                continue
            if node.tag == 'h2' or any(node.nodes('h2')):
                break
            if node.tag == 'p':
                paragraphs.append(node.text())
            elif node.tag not in ('table', 'section'):
                paragraphs.extend(p.text() for p in node.nodes('p'))
        result.append({'role':role, 'text':' '.join(paragraphs)})
    return document, result


def html_body(html, report, kind):
    from natural_narration import safety, assert_report
    from redfin_facts import HEADINGS
    data = assert_report(report)
    document, sections = html_sections(html)
    expected = [b['role'] for b in report['narration'] if b['role'] in HEADINGS]
    if kind == 'email':
        expected = expected[:3]  # The approved email excerpt, not the full blog.
    elif kind != 'blog':
        raise ValueError('CS07: unknown body channel')
    if [s['role'] for s in sections] != expected:
        raise ValueError('CS07: '+kind+' sections must be '+repr(expected))
    for section in sections:
        if section['role'] != 'local_happenings':
            stat(section['text'], section['role'], data)
    # Check the report body, not the existing site's navigation/signup chrome.
    # The approved site uses "ZIP codes" on its signup form outside this card.
    scope = content_scope(document)
    public = scope.text()
    safety(public)
    for paragraph in scope.nodes('p'):
        no_greeting(paragraph.text())
    if re.search(r'Get (?:this|next month.s) report every month|Get next month.s report|Own a home, or thinking of buying', public, re.I):
        raise ValueError('CS09: prohibited reader signup CTA')
    agent = report['presentation']['agent']
    allowed_headings = set(HEADINGS.values()) | {'For real estate agents'} | ({agent['name']} if agent else set())
    if any(h.text() not in allowed_headings for h in scope.nodes('h2')):
        raise ValueError('CS07: unapproved report section')
    expected_label = 'Talk to '+agent['name'] if agent else ("Claim this ZIP's market reports" if kind=='blog' else 'Claim this county’s market reports')
    expected_href = 'mailto:'+agent['email'] if agent else 'https://agentsautomated.com'
    # Identity/contact, navigation, news-source and unsubscribe links remain as
    # approved. Report-body action buttons must be the saved contact/recruit CTA.
    actions = [a for a in scope.nodes('a') if 'aa-link' in a.attrs.get('class','').split() or re.search(r'^(?:Talk to |Claim |Get (?:this|next)|Call |Contact |Sign up|Subscribe)', a.text(), re.I)]
    if not actions or any(a.text() != expected_label or a.attrs.get('href') != expected_href for a in actions):
        raise ValueError('CS09: unapproved '+kind+' CTA; expected '+repr(expected_label))
    allowed_links = {(expected_label,expected_href),('See the full report','https://agentsautomated.com/market/'+report['zip']),
                     ('Unsubscribe','https://agentsautomated.com/unsubscribe')}
    if agent:
        from phone_display import format_phone
        phone = format_phone(agent.get('phone'))
        allowed_links |= {(phone,'tel:'+''.join(c for c in phone if c.isdigit() or c=='+')),
                          (agent.get('email',''),'mailto:'+agent.get('email',''))}
    news_url = (report.get('localHappenings') or {}).get('sourceUrl')
    if news_url:allowed_links.add(('Source',news_url))
    if any(scope.nodes('button')) or any(n.attrs.get('type','').lower() in ('submit','button') for n in scope.nodes('input')):
        raise ValueError('CS09: unapproved action button in '+kind+' report body')
    for anchor in scope.nodes('a'):
        pair=(anchor.text(),anchor.attrs.get('href',''))
        managed_link=pair[0] in ('See the full report','Unsubscribe') and (pair[0],pair[1].split('?',1)[0]) in allowed_links
        if pair not in allowed_links and not managed_link:
            raise ValueError('CS09: unapproved link/CTA in '+kind+' report body: '+repr(anchor.text()))
    return sections
