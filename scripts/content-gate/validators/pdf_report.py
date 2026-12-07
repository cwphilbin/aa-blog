"""Retained pure money formatter only; no PDF or media renderer."""
import re

def money_figures(text,*,rounded=True,price_per_sqft=False):
    """Only replace numeric money expressions; never paraphrase narration."""
    from decimal import Decimal,ROUND_HALF_UP
    pattern=r"(?<![\w.$])([0-9][0-9,]*(?:\.[0-9]+)?)\s+(?:(thousand|million|billion)\s+)?dollars?(\s+per square foot)?\b"
    def replace(match):
        amount=Decimal(match[1].replace(',',''));scale=(match[2] or '').lower();unit=match[3]
        if unit:
            amount*= {'thousand':1000,'million':1000000,'billion':1000000000}.get(scale,1)
            value=format(amount,',f').rstrip('0').rstrip('.') if '.' in format(amount,',f') else format(amount,',f')
            return '$'+value+'/sq ft'
        if scale:return '$'+match[1].replace(',','')+{'thousand':'K','million':'M','billion':'B'}[scale]
        value=format(amount,',f');return '$'+(value.rstrip('0').rstrip('.') if '.' in value else value)
    text=re.sub(pattern,replace,text,flags=re.IGNORECASE)
    if not rounded:return text
    def display(match):
        amount=Decimal(match[1].replace(',',''))*{'':1,'K':1000,'M':1000000,'B':1000000000}[(match[2] or '').upper()]
        unit=match[3] or ''
        if price_per_sqft or unit:
            return '$'+format(amount.quantize(Decimal('1'),rounding=ROUND_HALF_UP),',f')+unit
        for scale,suffix,precision in [(1000000000,'B','.01'),(1000000,'M','.01'),(1000,'K','1')]:
            if amount>=scale:
                value=(amount/scale).quantize(Decimal(precision),rounding=ROUND_HALF_UP)
                if suffix=='K' and value==1000:return '$1M'
                digits=format(value,'f')
                return '$'+(digits.rstrip('0').rstrip('.') if '.' in digits else digits)+suffix
        return '$'+format(amount.quantize(Decimal('1'),rounding=ROUND_HALF_UP),'f')
    return re.sub(r'\$([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)([KMB](?![a-z]))?(\s*(?:/sq\s*ft\b|per square foot\b))?',display,text,flags=re.IGNORECASE)
