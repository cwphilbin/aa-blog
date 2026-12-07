"""Read-only aa-blog factual/HTML checks; retained unchanged from the approved rules.
No writer, TTS, video renderer, or media validation is included.
"""
import re


def format_phone(value):
    text = str(value or '').strip()
    digits = re.sub(r'\D', '', text)
    if len(digits) == 11 and digits.startswith('1'):
        digits = digits[1:]
    if len(digits) == 10:
        return f'({digits[:3]}) {digits[3:6]}-{digits[6:]}'
    return text
