import re,json,glob,os,sys
src='/Users/muratalagoz/StudioProjects/tarot/lib/cardDetailsStrings/'
def parse(t):
    out={};i=0
    for m in re.finditer(r'List<String>\s+(\w+)\s*=\s*(?:const\s*)?(?:<String>)?\[',t):
        i=m.end();items=[];cur=None;n=len(t)
        while i<n:
            c=t[i]
            if t.startswith('//',i): i=t.find('\n',i);continue
            if t.startswith('/*',i): i=t.find('*/',i)+2;continue
            if c in '"\'' :
                raw = t[i-1]=='r'
                q=t[i:i+3] if t[i:i+3] in ('"""',"'''") else c
                i+=len(q);b=[]
                while not t.startswith(q,i):
                    if t[i]=='\\' and not raw:
                        e=t[i+1];b.append({'n':'\n','t':'\t'}.get(e,e));i+=2
                    else: b.append(t[i]);i+=1
                i+=len(q);cur=(cur or '')+''.join(b);continue
            if c==',':
                if cur is not None: items.append(cur)
                cur=None
            if c==']':
                if cur is not None: items.append(cur)
                break
            i+=1
        out[m.group(1)]=items
    return out
if __name__=='__main__':
    res={}
    for f in sorted(glob.glob(src+'*.dart')):
        l=os.path.basename(f)[:2]
        res[l]=parse(open(f,encoding='utf8').read())
    json.dump(res,open(sys.argv[1],'w'),ensure_ascii=False)
    keys=list(res['en'])
    for k in keys: print(k,{l:len(res[l].get(k,[])) for l in res})
