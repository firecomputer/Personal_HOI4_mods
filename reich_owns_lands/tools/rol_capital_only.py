# ROL: RK decisions need only capital state; RK gets ownership; control to RK if GER/subject holds it, else enemy keeps control.
import re,glob,os,sys
MOD="/home/firecomputer/.local/share/Paradox Interactive/Hearts of Iron IV/mod/reich_owns_lands"
V="/home/firecomputer/.local/share/Steam/steamapps/common/Hearts of Iron IV"
RK=r'[A-Z]{3}'
def block(s,i):
    d=0
    for j in range(i,len(s)):
        if s[j]=='{': d+=1
        elif s[j]=='}':
            d-=1
            if d==0: return j
vp={}
for f in glob.glob(V+"/history/states/*.txt"):
    t=re.sub(r'#[^\n]*','',open(f,encoding="utf-8-sig",errors="ignore").read())
    sid=int(re.search(r'\bid\s*=\s*(\d+)',t).group(1))
    vp[sid]=max([float(b) for a,b in re.findall(r'victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)',t)] or [0])
OVERRIDE={"GER_the_fate_of_the_south_ural_area":251}  # RKL capital in event .10

def transfer_rewrite(t):
    n1=n2=0
    # block 2: not owned by GER/subject -> owner only, controller kept
    pat2=re.compile(r'(\t+)transfer_state_to = ('+RK+r') # ROL: own instead of occupy\n\1add_core_of = \2 # ROL\n\1set_state_controller_to = \2\n')
    def r2(m):
        nonlocal n2; n2+=1; i,x=m.group(1),m.group(2)
        return (f"{i}if = {{ # ROL: owner to RK; control to RK only if GER/subject holds it\n"
                f"{i}\tlimit = {{ ROL_rk_can_take_ownership = yes }}\n"
                f"{i}\tset_state_owner_to = {x}\n"
                f"{i}\tif = {{\n"
                f"{i}\t\tlimit = {{ is_controlled_by_ROOT_or_subject = yes }}\n"
                f"{i}\t\tset_state_controller_to = {x}\n"
                f"{i}\t}}\n"
                f"{i}\tadd_core_of = {x}\n"
                f"{i}}}\n")
    t=pat2.sub(r2,t)
    # block 1 / capital: owned by GER/subject -> full transfer if GER/subject controls, else owner only
    pat1=re.compile(r'(\t+)transfer_state_to = ('+RK+r')\n\1add_core_of = \2 # ROL\n')
    def r1(m):
        nonlocal n1; n1+=1; i,x=m.group(1),m.group(2)
        return (f"{i}if = {{ # ROL: GER/subject-held -> owner+controller, else owner only\n"
                f"{i}\tlimit = {{ is_controlled_by_ROOT_or_subject = yes }}\n"
                f"{i}\ttransfer_state_to = {x}\n"
                f"{i}\tset_state_controller_to = {x}\n"
                f"{i}}}\n"
                f"{i}else = {{\n"
                f"{i}\tset_state_owner_to = {x}\n"
                f"{i}}}\n"
                f"{i}add_core_of = {x} # ROL\n")
    t=pat1.sub(r1,t)
    return t,n1,n2

# ---- decisions
p=MOD+"/common/decisions/GER.txt"
src=open(p,encoding="utf-8").read()
cs=src.index("\nGER_reichskommissariats = {")+1
ce=block(src,src.index("{",cs))
cat=src[cs:ce+1]
out=[];pos=0;report=[]
for m in re.finditer(r'\n\t([A-Za-z_]+) = \{',cat):
    st=m.end()-1
    if st<pos: continue
    en=block(cat,st); d=cat[st:en+1]; name=m.group(1)
    a=re.search(r'\n\t\tavailable = \{',d)
    if a:
        a0=a.end()-1; a1=block(d,a0)
        ab=d[a0:a1+1]
        t=re.search(r'custom_trigger_tooltip = \{\s*tooltip = GER_reichskommissariat_highlighted_required_states\n',ab)
        if t:
            t0=t.start(); t1=block(ab,ab.index('{',t0))
            tb=ab[t0:t1+1]
            entries=[]
            for e in re.finditer(r'\n(\t+)(\d+) = \{',tb):
                b1=block(tb,e.end()-1); entries.append((int(e.group(2)),tb[e.start():b1+1]))
            ids=[x for x,_ in entries]
            cap=re.search(r'\n\t+(\d+) = \{(?:(?!\n\t\t\t\}).)*?set_state_flag = GER_RK_capital_state_trasferred',d,re.S)
            pick=OVERRIDE.get(name) or (int(cap.group(1)) if cap else max(ids,key=lambda x:vp.get(x,0)))
            assert pick in ids,(name,pick)
            keep=dict(entries)[pick]
            ind=re.match(r'\n(\t+)',tb[tb.index('\n',1):]).group(1)
            newtb=f"custom_trigger_tooltip = {{ # ROL: capital state only\n{ind}tooltip = GER_reichskommissariat_highlighted_required_states{keep}\n{ind[:-1]}}}"
            ab=ab[:t0]+newtb+ab[t1+1:]
            d=d[:a0]+ab+d[a1+1:]
            h=re.search(r'\n\t\thighlight_states = \{',d)
            if h:
                h0=h.end()-1; h1=block(d,h0)
                d=d[:h0]+"{ # ROL\n\t\t\thighlight_state_targets = {\n\t\t\t\tstate = %d\n\t\t\t}\n\t\t}"%pick+d[h1+1:]
            report.append(f"{name}: {len(ids)} -> {pick}")
    out.append(cat[pos:st]); out.append(d); pos=en+1
out.append(cat[pos:])
cat2="".join(out)
cat2,a1,a2=transfer_rewrite(cat2)
src=src[:cs]+cat2+src[ce+1:]
open(p,"w",encoding="utf-8").write(src)
print("\n".join(report)); print("decisions transfers:",a1,a2)

# ---- events (wuw_GER_reichskommissariats only; file has nothing else with ROL)
p=MOD+"/events/WUW_Germany.txt"
t=open(p,encoding="utf-8").read()
t,b1,b2=transfer_rewrite(t)
open(p,"w",encoding="utf-8").write(t)
print("events transfers:",b1,b2)

# ---- ROA (Ostasien): skip states that are KOR cores (dynamic, checked at decision time)
p=MOD+"/common/decisions/GER.txt"
t=open(p,encoding="utf-8").read()
s=t.index("\tGER_reichskommissariat_ostasien = {"); e=block(t,t.index("{",s))
d=t[s:e+1]
pat=r'(\n(\t+)GER_is_ROA_state = yes\n)(?!\t+NOT = \{ is_core_of = KOR \})'
d,n=re.subn(pat,lambda m:m.group(1)+m.group(2)+"NOT = { is_core_of = KOR } # ROL: keep Korean cores out of ROA\n",d)
t=t[:s]+d+t[e+1:]
open(p,"w",encoding="utf-8").write(t)
print("ROA KOR-core exclusions:",n)
