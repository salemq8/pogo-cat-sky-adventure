"""Arabic for PIL without raqm: joins the letters (presentation forms) and turns the line round."""
import unicodedata as u
def _f(c,k):
    try: return u.lookup(u.name(c)+' '+k+' FORM')
    except (KeyError,ValueError): return None
def ar(t):
    out=[]; n=len(t); i=0
    while i<n:
        c=t[i]
        if not _f(c,'ISOLATED'): out.append(c); i+=1; continue
        prev=i>0 and _f(t[i-1],'INITIAL') is not None
        if c=='ل' and i+1<n and t[i+1] in 'اأإآ': k={'ا':'ALEF','أ':'ALEF WITH HAMZA ABOVE','إ':'ALEF WITH HAMZA BELOW','آ':'ALEF WITH MADDA ABOVE'}[t[i+1]]; out.append(u.lookup(f"ARABIC LIGATURE LAM WITH {k} {'FINAL' if prev else 'ISOLATED'} FORM")); i+=2; continue
        nxt=_f(c,'INITIAL') is not None and i+1<n and _f(t[i+1],'FINAL') is not None
        out.append(_f(c,'MEDIAL' if prev and nxt else 'FINAL' if prev else 'INITIAL' if nxt else 'ISOLATED') or c); i+=1
    return ''.join(out[::-1])
