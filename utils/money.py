from __future__ import annotations

import re


def parse_rs(text: str) -> int:
    """
    Convert strings like:
      'Rs. 600'
      '600'
      'Rs. 1,200'
    into int 600 / 1200.
    """
    if text is None:
        return 0
    s = str(text)
    digits = re.sub(r"[^\d]", "", s)
    return int(digits) if digits else 0
