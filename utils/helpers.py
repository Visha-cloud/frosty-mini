import re


def parse_price(text: str) -> float:
    """Extract float price from string like £1.50, 85p or FREE"""
    if not text:
        return 0.0
    if "free" in text.lower():
        return 0.0
    text = text.strip().lower()
    pence_match = re.search(r'^(\d+)p$', text)
    if pence_match:
        return float(pence_match.group(1)) / 100
    match = re.search(r'[\d]+\.[\d]+|[\d]+', text.replace(",", ""))
    return float(match.group()) if match else 0.0