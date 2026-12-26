from heads2 import *
def num(h):
    t=h['t']; lv=h['lv']
    if lv==4:
        m=re.match(r'^([\dlI]{1,2})',t); return int(m[1].replace('l','1').replace('I','1')) if m else None
    m=re.match(r'^[\(（]?\s*(\d{1,2}|[lI가나다라마바사아자차카타파하])',t)
    if not m: return None
    return KO.index(m[1])+1 if m[1] in KO else int(m[1].replace('l','1').replace('I','1'))
def anomalies(H,lab):
    last={}; out=[]
    for h in H:
        lv=h['lv']
        if lv<=3:
            last={}; continue
        n=num(h); exp=last.get(lv,0)+1
        for k in list(last):
            if k>lv: del last[k]
        if n!=exp: out.append((lab(h['p']),round(h['y']),lv,h['t'][:38],f'기대 {exp}'))
        last[lv]=n or exp
    return out
