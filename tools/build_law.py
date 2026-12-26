import re,json,collections,os
B='/home/claude/legalize-kr/legalize-kr/kr/'
D={'근기법':'근로기준법/법률(법률)','노조법':'노동조합및노동관계조정법/법률(법률)','기간제법':'기간제및단시간근로자보호등에관한법률/법률','파견법':'파견근로자보호등에관한법률/법률','산안법':'산업안전보건법/법률','산재법':'산업재해보상보험법/법률','남녀고평법':'남녀고용평등과일ㆍ가정양립지원에관한법률/법률','근퇴법':'근로자퇴직급여보장법/법률','노위법':'노동위원회법/법률(법률)','공무원노조법':'공무원의노동조합설립및운영등에관한법률/법률','교원노조법':'교원의노동조합설립및운영등에관한법률/법률','고령자고용법':'고용상연령차별금지및고령자고용촉진에관한법률/법률','여객자동차법':'여객자동차운수사업법/법률','공유재산법':'공유재산및물품관리법/법률','지방교육자치법':'지방교육자치에관한법률/법률','징수법':'고용보험및산업재해보상보험의보험료징수등에관한법률/법률','헌법':'대한민국헌법/헌법','전자문서 및 전자거래 기본법':'전자문서및전자거래기본법/법률','지방공무원 수당 등에 관한 규정':'지방공무원수당등에관한규정/대통령령'}
for n in '민법 상법 형법 민사집행법 형사소송법 최저임금법 건설산업기본법 경비업법 근로복지기본법 선원법 신원보증법 지방자치법'.split(): D[n]=n+'/법률'
C={}
def load(f):
    if f in C: return C[f]
    s=open(B+f+'.md',encoding='utf8').read(); h,b=s.split('\n---\n',1); meta={k:re.search(k+": '?([^'\n]*)",h)[1] for k in('제목','공포일자','공포번호','시행일자','상태')}
    b=re.split(r'\n#+ *부칙',b)[0]; A={}
    P=re.split(r'\n#{2,6} (제\d+조(?:의\d+)?)(?: |\n|\()',b)
    raw=re.split(r'\n(?=#{2,6} )',b)
    for x in raw:
        m=re.match(r'#{2,6} 제(\d+)조(?:의(\d+))?\s*(?:\((.*?)\))?\s*\n',x+'\n')
        if m: A[m[1]+('의'+m[2] if m[2] else '')]=(m[3] or '',x[m.end():].strip())
    C[f]=(meta,A); return C[f]
if __name__=='__main__':
    st=json.load(open('/home/claude/nodong/spkg/st.json')); need=collections.OrderedDict(); miss=[]
    for o in st:
        if o['law']=='저작권법' or o['law'].startswith('구 '): continue
        need.setdefault(o['law'],set()).add(str(o['art'])+o['sub'])
    out={};M={}
    for l,arts in need.items():
        b=re.sub(r' 시행(령|규칙)$','',l); f=D.get(b)
        if not f: miss.append((l,sorted(arts))); continue
        if l!=b: f=f.split('/')[0]+'/'+l.split()[-1]
        if not os.path.exists(B+f+'.md'): miss.append((l,'파일없음',f)); continue
        m,A=load(f); M[l]=m
        for a in arts:
            if a in A: out.setdefault(l,{})[a]=A[a]
            else: miss.append((l,a))
    print('없음',miss); print(sum(len(v) for v in out.values())); [print(l,m) for l,m in M.items()]
    json.dump(dict(meta=M,arts=out),open('/home/claude/nodong/spkg/law.json','w'),ensure_ascii=False)
    print(max((len(t),l,a) for l,v in out.items() for a,(h,t) in v.items()), sum(len(t) for v in out.values() for h,t in v.values()))
    print([(l,a,h) for l,v in out.items() for a,(h,t) in v.items() if not t or not h][:40])
