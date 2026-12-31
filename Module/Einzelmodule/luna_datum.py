# Aus Luna-1.29-TEST.py, Funktion unverändert
import re
def datum_lesen(text, ende=False):
    """[TE] ab 1.23: Datum aus "31.12.2026", "31.12.26", "31.12.", "2026-12-31", "Ende 2026" oder "2027"
    (ein Jahr allein: bei ende=True der 31.12., sonst der 1.1.). Liefert ein date oder None (nicht raten)."""
    from datetime import date
    t = re.sub(r"\s+", " ", (text or "").strip().lower()).rstrip(".").strip()
    try:
        m = re.fullmatch(r"(\d{1,2})\.\s?(\d{1,2})\.?\s?(\d{4}|\d{2})?", t)
        if m:
            jahr = int(m.group(3)) if m.group(3) else date.today().year
            return date(jahr + 2000 if jahr < 100 else jahr, int(m.group(2)), int(m.group(1)))
        m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", t)
        if m:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        m = re.fullmatch(r"(ende\s+)?(\d{4})", t)
        if m:
            return date(int(m.group(2)), 12, 31) if (ende or m.group(1)) else date(int(m.group(2)), 1, 1)
    except ValueError:
        return None
    return None


