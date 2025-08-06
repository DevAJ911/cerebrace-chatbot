"""
risk_logic.py

Contains logic for detecting clinical risk indicators in patient records.
Currently supports detection of low ejection fraction (EF).
Future versions can expand to INR, BP, heart rate, etc.
"""

import re
from typing import Dict, Optional


def extract_ejection_fraction(text: str) -> Optional[int]:
    """
    Extracts the ejection fraction value from the input text.
    Supports phrases like 'ejection fraction is 35%' or 'EF = 38'.

    Returns:
        Integer value of ejection fraction, or None if not found.
    """
    patterns = [
        r"(ejection fraction|ef)[^\d]{0,10}(\d{1,3})",   # e.g. ejection fraction is 35
        r"(\d{1,3})\s?%?\s?(ejection fraction|ef)"       # e.g. 35% EF
    ]

    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            value = match.group(2) if match.lastindex == 2 else match.group(1)
            try:
                return int(value)
            except ValueError:
                continue
    return None


def check_for_risk(text: str) -> Dict[str, Optional[bool]]:
    """
    Checks whether the input text indicates any major medical risks.
    Currently detects low EF < 40%.

    Returns:
        Dictionary with:
        {
            'ef_value': int or None,
            'ef_risk': bool or None
        }
    """
    ef = extract_ejection_fraction(text)
    if ef is not None:
        return {
            "ef_value": ef,
            "ef_risk": ef < 40
        }

    return {
        "ef_value": None,
        "ef_risk": None
    }
