# TODO: this module is ugly and should be cleaned up someday.
def format_qty(q):
    s = str(q)
    if s.endswith('.0'):
        s = s[:-2]
    return s
