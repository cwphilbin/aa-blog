"""Read-only aa-blog factual/HTML checks; retained unchanged from the approved rules.
No writer, TTS, video renderer, or media validation is included.
"""
import calendar


import json


import re


from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


VERSION='market-context-v2-natural'


FIELDS={
 'median_sales_price':('MEDIAN SALE PRICE NSA ($)','Median sale prices','money'),
 'median_price_per_sqft':('MEDIAN SALE PRICE PER SQ.FT. ($)','Price per square foot','ppsf'),
 'active_listings':('ACTIVE LISTINGS','Available homes','count'),
 'days_on_market':('MEDIAN DAYS ON MARKET (DAYS)','Median days on market','days'),
 'homes_sold':('HOMES SOLD','Homes sold','count'),
 'sale_to_list':('AVERAGE SALE TO LIST RATIO (%)','Sale-to-final-list','percent'),
 'sale_to_original_list':('AVERAGE SALE TO ORIGINAL LIST RATIO (%)','Sale-to-original-list','percent'),
 **{'asking_'+side:('SHARE SOLD '+side.upper()+' LIST (%)',side.capitalize()+'-asking sales','percent') for side in ('above','at','below')},
}


NUMBER=re.compile(r'(?<![\w])[-+\u2212]?\$?\d[\d,]*(?:\.\d+)?(?:[KMB](?![a-z]))?%?',re.I)


WORD_NUMBER=r'zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion'


SPOKEN_STAT=re.compile(r'\b(?:'+WORD_NUMBER+r')\b(?:[\s-]+(?:'+WORD_NUMBER+r'|and|more|fewer|extra))*\s+(?:percent|per cent|homes?|listings?|days?|sales?|dollars?)\b',re.I)


MONTHS='January February March April May June July August September October November December'.split()


def period_month(value):
 """The source's ending month, never the publication or render month."""
 if isinstance(value,dict):
  value=value.get('period_end') or (value.get('redfin_comparison_values') or {}).get('current_period') or value.get('month')
 if not isinstance(value,str) or not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])(?:-\d{2})?',value):
  raise ValueError('CS04: verified source ending month required')
 return value[:7]


def period_footnote(value):
 month=period_month(value)
 return '*3 months ending '+MONTHS[int(month[5:7])-1]+' '+month[:4]


def period_phrase(value):
 month=period_month(value)
 return 'in the 3 months ending '+MONTHS[int(month[5:7])-1]


def period_pattern(value):
 month=period_month(value);year,n=map(int,month.split('-'))
 start_year,start_index=divmod(year*12+n-3,12)
 start=MONTHS[start_index];end=MONTHS[n-1]
 # Dates are metadata, not extra market quantities. Match only this window.
 range_start=start+(r'(?:\s+'+str(start_year)+r')?' if start_year==year else r'\s+'+str(start_year))
 return (r'\b(?:(?:in|over|during|for)\s+)?(?:the\s+)?(?:3|three)[ -]months?\s+(?:ending|ended)\s+'
         +end+r'(?:\s+'+str(year)+r')?\b|\b'+range_start+r'\s*(?:–|—|-|through|to)\s*'+end+r'(?:\s+'+str(year)+r')?\b')


def without_period(text,value):
 try:pattern=period_pattern(value)
 except ValueError:return text  # Without provenance, do not exempt any numeric token.
 return re.sub(r'\b(?:3|three)[ -]months?\b','',re.sub(pattern,'',text,flags=re.I),flags=re.I)


def validate_period_text(text,value,require_window=False):
 if re.search(r'3[ -]month rolling average',text,re.I):
  raise ValueError('CS04: use the dated three-month period, not rolling average')
 month_names='|'.join(MONTHS)
 # A count and bare month in one sentence would falsely narrow the window.
 for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])',text):
  if (re.search(r'\b\d[\d,]*\s+(?:homes?|sales|listings)\b',sentence,re.I)
      and re.search(r'\b(?:in|during|throughout)\s+(?:'+month_names+r')\b',sentence,re.I)):
   raise ValueError('CS04: a three-month count cannot be attributed to one month')
 if require_window and not re.search(period_pattern(value),text,re.I):
  raise ValueError('CS04: count narration must name '+period_phrase(value))


def active(data):
 return isinstance((data or {}).get('redfin_comparison_values'),dict)


def decimal(value):
 if value is None or isinstance(value,bool):return None
 try:
  result=Decimal(str(value))
  return result if result.is_finite() else None
 except InvalidOperation:return None


def number(value,places=1,signed=False):
 value=value.quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
 if value==0:value=abs(value)
 text=format(value,',f').rstrip('0').rstrip('.') if '.' in format(value,',f') else format(value,',f')
 return ('+' if signed and value>0 else '')+text


def display(value,unit):
 if unit in ('money','ppsf'):
  from pdf_report import money_figures
  return money_figures('$'+format(value,'f'),price_per_sqft=unit=='ppsf')
 return number(value,2 if unit=='percent' else 1)+('%' if unit=='percent' else '')


def fact(data,role):
 raw=data['redfin_comparison_values'];current_period=raw['current_period'];prior_period=raw['prior_period']
 if not re.fullmatch(r'\d{4}-\d{2}',current_period) or prior_period!=str(int(current_period[:4])-1)+current_period[4:] or current_period!=data['period_end'][:7]:
  raise ValueError('Market comparison must use the same month exactly one year earlier')
 field,label,unit=FIELDS[role]
 current=decimal(raw.get('current',{}).get(field));prior=decimal(raw.get('prior',{}).get(field))
 if current is None or prior is None:
  return {'role':role,'available':False,'label':label,'sentence':'A reliable prior-year comparison for '+label.lower()+' is unavailable.'}
 delta=current-prior;pct=delta/prior*100 if prior else None
 return {'role':role,'available':True,'label':label,'unit':unit,'current':str(current),'prior':str(prior),
         'currentDisplay':display(current,unit),'priorDisplay':display(prior,unit),
         'changePct':str(pct) if pct is not None else None,'changeDisplay':number(pct,1,True)+'%' if pct is not None else 'percentage change undefined from zero',
         'difference':str(delta),'direction':'up' if delta>0 else 'down' if delta<0 else 'unchanged',
         'currentPeriod':current_period,'priorPeriod':prior_period}


def clause(f):
 if not f['available']:return f['sentence'].rstrip('.')
 text=f['currentDisplay']+' versus '+f['priorDisplay']+' a year ago ('+f['changeDisplay']
 if f['unit']=='percent':text+=' relative; '+number(Decimal(f['difference']),2,True)+' percentage points'
 return text+')'


def sentence(data,role):
 if role=='asking_mix':
  parts=[FIELDS['asking_'+s][1]+' were '+clause(fact(data,'asking_'+s)) for s in ('above','at','below') if fact(data,'asking_'+s)['available']]
  return '; '.join(parts)+'.' if parts else 'Reliable prior-year asking-share comparisons are unavailable.'
 if role=='sale_to_list':
  parts=[FIELDS[r][1]+' averaged '+clause(fact(data,r)) for r in ('sale_to_list','sale_to_original_list') if fact(data,r)['available']]
  return '; '.join(parts)+'.' if parts else 'A reliable prior-year comparison for asking-price ratios is unavailable.'
 f=fact(data,role)
 if not f['available']:return f['sentence']
 if role=='homes_sold':
  return f['currentDisplay']+' homes sold '+period_phrase(data)+' versus '+f['priorDisplay']+' a year ago ('+f['changeDisplay']+').'
 if role=='days_on_market':
  return 'Median days on market was '+f['currentDisplay']+' days versus '+f['priorDisplay']+' days a year ago ('+f['changeDisplay']+').'
 verb='were' if role=='median_sales_price' else 'totaled' if role=='active_listings' else 'was'
 tail=' days' if role=='days_on_market' else ''
 return f['label']+' '+verb+' '+clause(f)+tail+'.'


def headline(data,zip_code):
 f=fact(data,'median_sales_price')
 if not f['available']:return 'Housing market report for '+zip_code
 month=calendar.month_abbr[int(f['priorPeriod'][5:7])]
 result=f"Home prices in {zip_code}: {f['currentDisplay']} vs {f['priorDisplay']} last {month} ({f['changeDisplay']})"
 if len(result)>100:raise ValueError('Comparison headline exceeds the platform title limit')
 return result


def exempt(text,zip_code):
 text=re.sub(r'\b'+re.escape(zip_code)+r'\b','',text)
 text=re.sub(r'\b\d{4}-\d{2}(?:-\d{2})?\b','',text)
 text=re.sub(r'\b(?:'+ '|'.join(MONTHS)+r'|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}(?:,\s*\d{4})?\b','',text,flags=re.I)
 text=re.sub(r'\b20\d{2}\b(?!\s+(?:homes|listings|sales|days))','',text)
 return text


def issues(text,data,zip_code,*,news=False):
 """Only exact code-produced comparisons may introduce market-stat figures."""
 remainder=str(text)
 claims=[headline(data,zip_code),*(sentence(data,r) for r in ('median_sales_price','median_price_per_sqft','active_listings','days_on_market','homes_sold','asking_mix','sale_to_list'))]
 for claim in sorted(claims,key=len,reverse=True):remainder=remainder.replace(claim,'')
 remainder=exempt(remainder,zip_code)
 market=bool(re.search(r'median|home prices?|home values?|homes? (?:sold|for sale)|listings?|inventory|days on market|asking|sale.to.list|square foot',remainder,re.I))
 if (not news or market) and (NUMBER.search(remainder) or SPOKEN_STAT.search(remainder) or re.search(r'\b(?:twice|double[ds]?|triple[ds]?|half)\b',remainder,re.I)):
  return ['market statistic lacks its exact code-computed current, prior-year and percentage comparison']
 return []


def context(data,zip_code):
 return {'version':VERSION,'zip':zip_code,'headline':headline(data,zip_code),
         'inputs':data['redfin_comparison_values'],
         'facts':{r:fact(data,r) for r in FIELDS},'sentences':{r:sentence(data,r) for r in ('median_sales_price','median_price_per_sqft','active_listings','days_on_market','homes_sold','asking_mix','sale_to_list')}}
