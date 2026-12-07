"""Read-only aa-blog factual/HTML checks; retained unchanged from the approved rules.
No writer, TTS, video renderer, or media validation is included.
"""
import copy


import json


import re


from decimal import Decimal


VERSION = 'content-standard-2026-11-24-periods-v4'


ROLES = ('median_sales_price', 'median_price_per_sqft', 'active_listings', 'days_on_market', 'homes_sold')


HEADLINE_LIMIT = 80


def headline_limit(zip_code):
    return HEADLINE_LIMIT


NUMERIC = re.compile(r'(?<![\w])\$?\d[\d,]*(?:\.\d+)?(?:[KM](?![a-z]))?%?', re.I)


FORBIDDEN = re.compile(r'\b(?:minus|plus|ZIP code|percentage points|relative)\b|Redfin|historical|(?<!\w)[+\-\u2212]\s*\$?\d|\bversus\b.*\ba year ago\s*\(', re.I)


def safety(text):
    if not isinstance(text,str) or not text.strip():raise ValueError('CS07: missing narration')
    violation=FORBIDDEN.search(text)
    if violation:raise ValueError('CS07: prohibited narration expression '+repr(violation.group()[:120])+'. Repair this exact expression, including in county news, while preserving supplied facts; do not return the rejected wording unchanged.')
    return text


def figures(text):
    return [m.group().replace(',', '') for m in NUMERIC.finditer(text)]


def facts(data):
    from market_context import fact
    return {role: fact(data, role) for role in ROLES}


def selected(data, *, zip_code=None, source=None):
    """Largest absolute available YoY movement, stable tie order; ratios excluded."""
    available = [(role, f) for role, f in facts(data).items()
                 if f['available'] and f['changePct'] is not None]
    if not available:
        raise ValueError('CS08: no verified headline comparison')
    ranked = sorted(available, key=lambda pair: abs(Decimal(pair[1]['changePct'])), reverse=True)
    if zip_code is None:
        return ranked[0]
    for role, f in ranked:
        if headline_for_fact(role, f, zip_code, source) is not None:
            return role, f
    raise ValueError('CS08: no verified statistic fits the stored primary name, ZIP and '+str(headline_limit(zip_code))+'-character limit')


def magnitude(f):
    from market_context import number
    return number(abs(Decimal(f['changePct'])), 1) + '%'


def spoken_direction(f):
    return 'unchanged' if magnitude(f) == '0%' else f['direction']


def change(f):
    return 'unchanged from a year ago' if spoken_direction(f) == 'unchanged' else f['direction'] + ' ' + magnitude(f) + ' from a year ago'


def headline_for_fact(role, f, zip_code, source):
    from neighborhood_names import label
    labels = {'median_sales_price':'home values', 'median_price_per_sqft':'price per sq ft',
              'active_listings':'homes for sale', 'days_on_market':'days on market', 'homes_sold':'home sales'}
    direction = {'up':'rose', 'down':'fell', 'unchanged':'unchanged'}[f['direction']]
    tail = labels[role] + ' ' + direction + ' ' + magnitude(f) + ' vs last year'
    for primary in (False, True):
        result = label(zip_code, source, primary) + ' ' + tail
        if len(result) <= headline_limit(zip_code):
            return result
    return None


def title(data, zip_code, source, youtube=False):
    from neighborhood_names import label
    from market_context import number
    import calendar
    role, f = selected(data) if youtube else selected(data, zip_code=zip_code, source=source)
    labels = {'median_sales_price': 'prices', 'median_price_per_sqft': 'price/sq ft',
              'active_listings': 'listings', 'days_on_market': 'selling time', 'homes_sold': 'sales'}
    movement = f['direction'] + ' ' + magnitude(f) if Decimal(f['changePct']) else 'flat'
    if youtube:
        labels.update(median_sales_price='Home Prices', median_price_per_sqft='Price per Sq Ft',
                      active_listings='Homes for Sale', days_on_market='Selling Time', homes_sold='Home Sales')
        rounded = number(abs(Decimal(f['changePct'])), 0) + '%'
        movement = f['direction'].capitalize() + ' ' + rounded if Decimal(f['changePct']) else 'Unchanged'
        period = f['currentPeriod']
        suffix = ' | ' + calendar.month_abbr[int(period[5:7])] + ' ' + period[:4]
        for primary in (False, True):
            place = label(zip_code, source, primary)
            # ZIP follows the fact so place + result occupy the visible start.
            area = place[:-8]
            result = area + ' ' + labels[role] + ' ' + movement + ' in a Year (' + zip_code + ')' + suffix
            if len(result) <= 100:
                return result
    else:
        return headline_for_fact(role, f, zip_code, source)
    raise ValueError('CS08/CS11: exact primary name, ZIP and factual headline cannot fit; approval needed')


def geography(event):
    from neighborhood_names import names, spoken, label
    record = names(event)
    if not record:
        raise ValueError('CS02: stored neighborhood names required')
    return record, label(event['zipCode'], record), spoken(event['zipCode'], record)


def five_year(data, role):
    stem = {'median_sales_price': 'median_price', 'active_listings': 'active_listings'}.get(role)
    if not stem:
        return None
    value = data.get('five_year_' + stem + '_text', '')
    match = re.search(r'5 years: (up|down) ((?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?%) since', value)
    if match:
        if Decimal(match[2][:-1].replace(',',''))==0:
            return {'direction':'unchanged','period':'five years ago'}
        return {'direction': match[1], 'magnitude': match[2], 'period': 'five years ago'}
    if '5 years: unchanged since' in value:
        return {'direction': 'unchanged', 'period': 'five years ago'}
    return None


def constraints(data):
    from market_context import fact, number
    result = {}
    for role, f in facts(data).items():
        if not f['available'] or f['changePct'] is None:
            result[role] = {'available': False}
            continue
        result[role] = {'available': True, 'current': f['currentDisplay'], 'change': change(f),
                        'direction': spoken_direction(f), 'magnitude': magnitude(f),
                        'prior': f['priorDisplay'], 'fiveYear': five_year(data, role),
                        'unit': f['unit']}
        if role == 'homes_sold':
            from market_context import period_phrase
            result[role]['period'] = period_phrase(data)
    shares = {side: fact(data, 'asking_' + side) for side in ('above', 'at', 'below')}
    usable = {side: f for side, f in shares.items() if f['available']}
    if usable:
        side, f = max(usable.items(), key=lambda pair: Decimal(pair[1]['current']))
        result['asking_mix'] = {'available': True, 'side': side,
            'majority': Decimal(f['current']) > 50,
            'comparison': 'more' if f['direction'] == 'up' else 'fewer' if f['direction'] == 'down' else 'the same share',
            'instruction': 'No numeric figures. '+('Most homes sold '+side+' asking' if Decimal(f['current'])>50 else side.capitalize()+' asking was the largest group')+', '+('more common than last year' if f['direction']=='up' else 'less common than last year' if f['direction']=='down' else 'unchanged from last year')+'. Explain this single takeaway without calling a nonmajority most.'}
    if 'asking_mix' in result:
        group=result['asking_mix']
        start=('Most homes sold '+group['side']+' asking') if group['majority'] else group['side'].capitalize()+' asking was the largest sales group'
        comparison='more common than last year' if group['comparison']=='more' else 'fewer than last year' if group['comparison']=='fewer' else 'the same share as last year'
        group['narration']=start+', '+comparison+'.'
    focus={'median_sales_price':'buyers compare budgets with completed sale prices','median_price_per_sqft':'buyers compare similar size and property condition','active_listings':'buyers choose among the actual available selection','days_on_market':'sellers plan a marketing timeline from median days on market, not a promised sale date','homes_sold':'sellers use completed transaction evidence when reviewing their asking price; counts cover the code-supplied 3-month window, never the ending month alone'}
    for role,meaning in focus.items():result[role]['decisionFocus']=meaning
    ratio = fact(data, 'sale_to_list')
    if ratio['available']:
        gap = Decimal(ratio['current']) - 100
        displayed_gap=number(abs(gap),1)+'%'
        result['sale_to_list'] = {'available': True, 'gap': displayed_gap,
            'side': 'at' if Decimal(displayed_gap[:-1])==0 else 'under' if gap < 0 else 'over',
            'instruction': 'Explain the gap to final asking in plain words, with one practical implication; no ratio recitation.'}
    return result


def validate_chart(text, role, data):
    safety(text)
    from content_structure import no_greeting, takeaway
    no_greeting(text)
    from market_context import validate_period_text, without_period
    validate_period_text(text, data, require_window=role=='homes_sold')
    contract = constraints(data).get(role)
    if not contract or not contract.get('available'):
        if figures(text):
            raise ValueError('CS01: unavailable comparison cannot acquire numbers')
        return
    if re.search(r'\bwill\b|(?:can|should) expect.{0,35}(?:sale|sell|interest|offer)|strong offers|steady interest',text,re.I):
        raise ValueError('CS01/CS07: '+role+' must not say will, can expect, should expect, strong offers, or steady interest. Replace that exact phrase with a concrete action such as sellers can review completed comparable sales before choosing an asking price; preserve all numeric facts.')
    if role == 'asking_mix':
        if figures(text) or contract['side'] not in text.lower() or (re.search(r'\bmost\b', text, re.I) and not contract['majority']):
            raise ValueError('CS07: asking mix must be one truthful nonnumeric takeaway')
        expected = contract['comparison']
        if not re.search(r'\b' + re.escape(expected) + r'\b', text, re.I) or not re.search(r'last year|year ago', text, re.I):
            raise ValueError('CS07: asking takeaway lost its prior-year direction')
        return
    if role == 'sale_to_list':
        side={'under':r'under|below|less than','over':r'over|above|more than','at':r'at|equal to|same as'}[contract['side']]
        zero_gap=contract['gap']=='0%' and contract['side']=='at'
        side_matches=bool(re.search(r'\b(?:'+side+r')\b',text,re.I))
        if zero_gap:
            side_matches=bool(re.search(r'\b(?:at|equal to|same as)(?:\s+(?:the|their|its))?(?:\s+final)?\s+asking\b',text,re.I))
        if (not zero_gap and contract['gap'] not in text) or not side_matches or 'asking' not in text.lower():
            raise ValueError('CS07: final-asking gap or direction changed; expected '+contract['gap']+' '+contract['side']+' final asking; observed numbers='+str(figures(text)))
        if any(n not in figures(contract['gap']) for n in figures(text)):
            raise ValueError('CS07: ratio narration adds an unsupported number')
        takeaway(text, role)
        return
    required = figures(contract['current']) + ([] if contract['direction'] == 'unchanged' else figures(contract['magnitude']))
    observed = figures(without_period(text, data))
    allowed = set(required)
    history = contract.get('fiveYear')
    if history and history.get('magnitude'):
        allowed.update(figures(history['magnitude']))
    if any(number not in allowed for number in observed) or not all(number in observed for number in required):
        raise ValueError('CS01/CS07: '+role+' requires '+str(required)+'; supplied numbers '+str(observed))
    if not re.search(r'year ago|last year|this time last year|year.over.year', text, re.I):
        raise ValueError('CS07: missing year-over-year comparison')
    direction_words = {'up': r'up|rose|risen|increased|higher', 'down': r'down|fell|fallen|decreased|lower', 'unchanged': r'unchanged|steady|flat'}
    if not re.search(r'\b(?:' + direction_words[contract['direction']] + r')\b', text, re.I):
        raise ValueError('CS07: wrong comparison direction')
    if history:
        if not re.search(r'five years ago|five.year', text, re.I) or history['direction'] not in text.lower():
            raise ValueError('CS06: missing five-year direction for ' + role)
        if history.get('magnitude') and not all(value in observed for value in figures(history['magnitude'])):
            raise ValueError('CS06: missing five-year change for ' + role)
    # A chart's current, prior, and change must not all be read back.
    if contract['prior'] != contract['current'] and any(number in observed for number in figures(contract['prior'])):
        raise ValueError('CS07: narration reads every comparison figure on the slide')
    takeaway(text, role)


def opening_repair_details(text,event,data,role):
    """Explain the exact missing facts to the existing writer retry; never rewrite copy."""
    from market_context import fact,period_pattern,period_phrase
    lead=fact(data,role);prefix='In '+geography(event)[2]+', '
    body=text[len(prefix):] if text.startswith(prefix) else text
    missing=[]
    if not text.startswith(prefix):missing.append(prefix)
    if spoken_direction(lead)!='unchanged':
        missing.extend(value for value in figures(magnitude(lead)) if value not in figures(body))
    if not re.search(r'last year|year ago|year.over.year',body,re.I):missing.append('from a year ago')
    directions={'up':r'up|rose|increased|higher','down':r'down|fell|declined|decreased|lower','unchanged':r'unchanged|steady|flat'}
    if not re.search(r'\b(?:'+directions[spoken_direction(lead)]+r')\b',body,re.I):missing.append(spoken_direction(lead))
    if role=='homes_sold' and re.search(r'\b\d[\d,]*\s+homes?\b',body,re.I) and not re.search(period_pattern(data),body,re.I):
        missing.append(period_phrase(data))
    return '; exact missing required phrase/number(s)='+json.dumps(missing)+'; repair this opening only, preserving its verified fact and the 25-word limit'


def validate_opening(text,event,data,role):
    safety(text)
    prefix='In '+geography(event)[2]+', '
    sentence_body=text[len(prefix):] if text.startswith(prefix) else text
    if not text.startswith(prefix) or len(text.split())>25 or len(re.split(r'(?<=[.!?])\s+(?=[A-Z])',sentence_body))!=1:
        raise ValueError('CS02/CS08: opening must start '+repr(prefix)+' and be ONE sentence of at most 25 words; shorten the implication, not the statistic')
    from market_context import fact
    lead=fact(data,role);body=text[len(prefix):]
    if not lead['available'] or lead.get('changePct') is None:
        raise ValueError('CS01/CS08: required '+role+' prior-year comparison is unavailable; no comparison may be invented')
    allowed=set(figures(lead['currentDisplay'])+figures(magnitude(lead))+['3'])
    if (spoken_direction(lead)!='unchanged' and not all(value in figures(body) for value in figures(magnitude(lead)))) or any(n not in allowed for n in figures(body)) or not re.search(r'last year|year ago|year.over.year',body,re.I):
        raise ValueError('CS08: opening must preserve its one selected change and year comparison; required change='+magnitude(lead)+'; allowed numeric tokens='+str(sorted(allowed))+'; observed='+str(figures(body))+opening_repair_details(text,event,data,role))
    direction={'up':r'up|rose|increased|higher','down':r'down|fell|declined|decreased|lower','unchanged':r'unchanged|steady|flat'}[spoken_direction(lead)]
    if not re.search(r'\b(?:'+direction+r')\b',body,re.I):raise ValueError('CS08: opening changed direction'+opening_repair_details(text,event,data,role))
    meaning=re.split(r'year ago|last year|year.over.year',body,flags=re.I)[-1]
    if re.search(r'\b(?:wait|will|hold)\b|expect.{0,20}(?:fall|rise|lower|higher)',meaning,re.I) or not re.search(r'compar|budget|pric|review|offer|negotiat|choos|choic|options|selection|plan',meaning,re.I):
        raise ValueError('CS08: use a grounded reader decision such as comparing budgets or recent sales, not advice to time the market')
    return text


def assert_report(report):
    if report.get('contentStandardVersion') != VERSION:
        raise ValueError('CS01: current content standard required')
    from market_context import context
    raw = report['marketContext']['inputs']
    data = {'redfin_comparison_values':raw,'period_end':raw['current_period']+'-01'}
    if context(data, report['zip']) != report['marketContext']:
        raise ValueError('CS01: computed facts changed')
    # The exact five-year facts were registered with this report and validated
    # against the deck at generation, never recalculated by a channel writer.
    for role, stem in [('median_sales_price','median_price'),('active_listings','active_listings')]:
        history = report['contentFacts'][role].get('fiveYear')
        if history:
            text = '5 years: ' + history['direction']
            if history.get('magnitude'):text += ' ' + history['magnitude']
            data['five_year_'+stem+'_text'] = text + ' since baseline'
    if constraints(data) != report['contentFacts'] or title(data,report['zip'],report) != report['hook'].rstrip('.'):
        raise ValueError('CS01/CS08: report facts/headline changed')
    opening_event={'zipCode':report['zip'],'neighborhoodNames':report['neighborhoodNames']}
    validate_opening(report['tldr'],opening_event,data,selected(data, zip_code=report['zip'], source=report)[0])
    validate_opening(report['narration'][0]['text'],opening_event,data,'median_sales_price')
    for beat in report['narration']:
        safety(beat['text'])
        if beat['role'] in constraints(data):validate_chart(beat['text'],beat['role'],data)
    return data
