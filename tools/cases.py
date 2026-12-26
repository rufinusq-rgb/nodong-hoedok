from laws import *
import json,collections
CASE=re.compile(r'(?<!\d)((?:19|20)?\d{2}(?:다카|다|두|도|누|므|마|모|헌바|헌마|헌가|헌라|헌나|구합|구단|나|노|가합|가단|재다|재두)\d{1,6})(?!\d)')
def cases():
    out=[]
    for i in range(613):
        s,P=stream(i)
        for m in CASE.finditer(s):
            pre=s[max(0,m.start()-40):m.start()]; post=s[m.end():m.end()+12]
            out.append(dict(i=i,s=m.start(1),e=m.end(1),no=m[1],pre=pre,post=post))
    return out
if __name__=='__main__':
    C=cases(); print(len(C),len({c['no'] for c in C}))
    bad=[c for c in C if not re.search(r'(선고|결정|자|,|·|및|등)$',c['pre']) ]
    print(len(bad)); [print(lab(c['i']),c['pre'][-22:],'|',c['no'],'|',c['post']) for c in bad]
