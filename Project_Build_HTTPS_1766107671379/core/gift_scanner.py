import re
from datetime import datetime

class GiftScannerEngine:
    """
    Refactored Logic from the original gift_card_scanner.py
    """
    def __init__(self, patterns):
        self.patterns = patterns

    def luhn_check(self, number):
        if not number.isdigit(): return False
        digits = [int(d) for d in number]
        for i in range(len(digits) - 2, -1, -2):
            digits[i] *= 2
            if digits[i] > 9: digits[i] -= 9
        return sum(digits) % 10 == 0

    def scan_line(self, line, brands, types, strictness='medium', context_check=None):
        results = []
        for brand in brands:
            if brand not in self.patterns: continue
            brand_patterns = self.patterns[brand]
            
            for data_type in types:
                if data_type not in brand_patterns: continue
                
                for format_name, pattern in brand_patterns[data_type].items():
                    matches = re.finditer(pattern, line, re.IGNORECASE)
                    for match in matches:
                        value = match.group(0)
                        
                        # Context check injection
                        if strictness == 'medium' and context_check and not context_check(line):
                            continue
                            
                        # Strict validation
                        if strictness == 'strict' and (data_type == 'bank_card' or 'card_number' in value):
                            clean = re.sub(r'\D', '', value)
                            if not self.luhn_check(clean): continue

                        results.append({
                            'type': data_type,
                            'brand': brand,
                            'format': format_name,
                            'value': value
                        })
        return results