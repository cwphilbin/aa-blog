"""Read-only aa-blog factual/HTML checks; retained unchanged from the approved rules.
No writer, TTS, video renderer, or media validation is included.
"""
import calendar


import copy


import re


from decimal import Decimal


VERSION = 'stored-neighborhoods-v1'


FIELDS = ('name_1', 'name_2', 'full')


def names(source):
    if not isinstance(source, dict):
        return None
    for candidate in (source.get('territory'), source.get('neighborhoodNames'), (source.get('pdfReport') or {}).get('neighborhoodNames'), source,
                      (source.get('deckPayload') or {}).get('data'), source.get('presentation')):
        if not isinstance(candidate, dict):
            continue
        if candidate is not source and isinstance(candidate.get('neighborhoodNames'), dict):
            candidate = candidate['neighborhoodNames']
        if isinstance(candidate.get('name_1'), str) and candidate['name_1']:
            record = {key: candidate.get(key, '') for key in FIELDS}
            if not all(isinstance(v, str) and not re.search(r'[\x00-\x1f\x7f]', v) for v in record.values()) or not record['full']:
                raise ValueError('Invalid stored neighborhood names')
            return record
    return None


def label(zip_code, source, primary=False):
    record = names(source)
    if not isinstance(zip_code, str) or not re.fullmatch(r'[0-9]{5}', zip_code) or not record:
        raise ValueError('Stored neighborhood names and a five-digit ZIP are required')
    area = record['name_1']
    if record['name_2'] and not primary:
        area += ' & ' + record['name_2']
    return area + ' (' + zip_code + ')'


def spoken(zip_code, source):
    record = names(source)
    label(zip_code, source)
    return record['name_1'] + (' and ' + record['name_2'] if record['name_2'] else '') + ', ' + zip_code
