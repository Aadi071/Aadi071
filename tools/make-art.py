# Draws the SVG files in assets/. Needs fonttools and brotli in the folder given as the first argument,
# and the npm packages @fontsource-variable/archivo and @fontsource/jetbrains-mono in fonts/.
# Writes to neon/assets/.
import sys,os,random,math
sys.path.insert(0,sys.argv[1])
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F='fonts/node_modules/'
def var(**a):
    f=TTFont(F+'@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2'); f.flavor=None
    return instantiateVariableFont(f,a)
FONTS={'big':var(wght=850,wdth=118),'head':var(wght=720,wdth=106),'body':var(wght=440,wdth=100),
 'mono':TTFont(F+'@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2')}
def layout(s,font,size,track=0):
    f=FONTS[font]; gs=f.getGlyphSet(); cm=f.getBestCmap(); k=size/f['head'].unitsPerEm; x=0; out=[]
    for ch in s:
        if ord(ch) not in cm: raise SystemExit(f'no glyph {ch!r} in {font}')
        g=cm[ord(ch)]; out.append((g,x)); x+=gs[g].width*k+track
    return f,gs,k,out,x
def text(s,x,y,font,size,fill,track=0,anchor='l',extra=''):
    f,gs,k,out,w=layout(s,font,size,track)
    if anchor=='r': x-=w
    p=SVGPathPen(gs,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'))
    for g,dx in out: gs[g].draw(TransformPen(p,(k,0,0,-k,x+dx,y)))
    return f'<path {extra} fill="{fill}" d="{p.getCommands()}"/>'
def width(s,font,size,track=0): return layout(s,font,size,track)[4]
T={'dark':dict(bg='#0b0e14',edge='#1f2530',ink='#f2f4f8',mute='#98a2b3',dim='#3a4352',ok='#37c871',warn='#ffb224',a='#5b9dff'),
   'light':dict(bg='#f5f7fa',edge='#d9dfe8',ink='#0c1118',mute='#566173',dim='#bcc5d2',ok='#178a4c',warn='#c26a00',a='#1f66e0')}
def svg(w,h,label,css,body,c):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{css}'
     '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
     f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{c["bg"]}" stroke="{c["edge"]}" stroke-width="2"/>{body}</svg>')
def dots(pts,color,r,extra=''):
    return f'<path {extra} fill="none" stroke="{color}" stroke-width="{2*r}" stroke-linecap="round" d="{"".join(f"M{x} {y}h0" for x,y in pts)}"/>'
class Loop:
    """Looping reveals. Without animation, everything shows its final state."""
    def __init__(s,secs): s.secs=secs; s.css=''; s.n=0
    def _add(s,kf,ease='linear',more=''):
        s.n+=1; s.css+=f'@keyframes k{s.n}{{{kf}}}.k{s.n}{{animation:k{s.n} {s.secs}s {ease} infinite;{more}}}'; return f'class="k{s.n}"'
    def show(s,at): return s._add(f'0%,{at}%{{opacity:0}}{at+2}%,97%{{opacity:1}}100%{{opacity:0}}')
    def draw(s,a,b): return s._add(f'0%,{a}%{{stroke-dashoffset:1;opacity:0}}{a+.1}%{{stroke-dashoffset:1;opacity:1}}{b}%,97%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}',more='stroke-dasharray:1;')
    def steps(s,xs,a,b):
        n=len(xs)-1; kf=f'0%{{transform:translateX({xs[0]-xs[-1]:.1f}px)}}'
        for i,x in enumerate(xs):
            p=a+(b-a)*i/n; q=a+(b-a)*(i+1)/n-.01 if i<n else 100
            kf+=f'{p:.2f}%,{q:.2f}%{{transform:translateX({x-xs[-1]:.1f}px)}}'
        return s._add(kf)
def hero(c):
    W,H=1200,640; cols=68; pitch=16.4; x0=(W-(cols-1)*pitch)/2; y0=278
    pts=[(round(x0+(i%cols)*pitch,1),round(y0+(i//cols)*pitch,1)) for i in range(1171)]
    miss=[pts[i] for i in (3*68+51,7*68+17,10*68+60,14*68+36)]; good=[p for p in pts if p not in miss]
    css=('@keyframes sweep{from{transform:translateX(-1200px)}to{transform:none}}.sweep{animation:sweep 3.4s cubic-bezier(.45,.05,.35,1) .5s both}'
     '@keyframes bar{0%{transform:translateX(-1160px);opacity:0}6%{opacity:1}94%{opacity:1}100%{transform:none;opacity:0}}.bar{opacity:0;animation:bar 3.4s cubic-bezier(.45,.05,.35,1) .5s both}'
     '@keyframes ring{0%{transform:scale(.4);opacity:0}30%{opacity:1}100%{transform:scale(1);opacity:1}}.ring{transform-box:fill-box;transform-origin:center;animation:ring .7s cubic-bezier(.2,.9,.3,1) both}'
     '@keyframes in{from{opacity:0}to{opacity:1}}.in{animation:in .8s ease 4.2s both}')
    b=f'<defs><clipPath id="s"><rect class="sweep" width="{W}" height="{H}"/></clipPath></defs>'
    b+=text('Aadi Sharma',50,132,'big',112,c['ink'],-3)
    b+=text('Software developer. I build systems that',54,192,'body',31,c['mute'])+text('check their own work.',54,232,'head',31,c['ink'])
    b+=text('Full stack',1148,82,'body',25,c['mute'],anchor='r')+text('AI retrieval',1148,116,'body',25,c['mute'],anchor='r')+text('CI and platform',1148,150,'body',25,c['mute'],anchor='r')
    b+=dots(pts,c['dim'],3.6)+f'<g clip-path="url(#s)">{dots(good,c["ok"],4.6)}{dots(miss,c["warn"],5.6)}</g>'
    for i,(x,y) in enumerate(miss):
        d=.5+3.4*(.25+.5*x/W); b+=f'<circle class="ring" style="animation-delay:{d:.2f}s" cx="{x}" cy="{y}" r="15" fill="none" stroke="{c["warn"]}" stroke-width="3"/>'
    b+=f'<rect class="bar" x="1160" y="262" width="3" height="306" rx="1.5" fill="{c["ink"]}"/>'
    b+=f'<g>{text("1,171 test files in a public project.",54,606,"body",25,c["mute"])}</g>'
    b+=f'<g class="in">{text("orphan-tests found the 4 its CI never runs.",1148,606,"head",25,c["warn"],anchor="r")}</g>'
    return svg(W,H,'Aadi Sharma, software developer. A field of 1,171 dots, one per test file in a public project. A scan turns them green, except the 4 that CI never runs.',css,b,c)
CW,CH=640,440
def button(right,y,c,label='open'):
    w=width(label,'head',21); x=right-w-62
    return (f'<rect x="{x:.0f}" y="{y}" width="{w+62:.0f}" height="38" rx="19" fill="{c["a"]}"/>'+text(label,x+18,y+26,'head',21,c['bg'])
      +f'<g class="go"><path d="M{right-34} {y+19}h15m-7 -7l7 7l-7 7" fill="none" stroke="{c["bg"]}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></g>')
GO='@keyframes go{0%,60%,100%{transform:none}80%{transform:translateX(5px)}}.go{animation:go 1.8s ease-in-out infinite}'
def frame(title,line1,line2,c):
    return button(CW-30,36,c)+text(title,36,66,'head',36,c['ink'],-.4)+text(line1,36,CH-62,'body',25,c['mute'])+text(line2,36,CH-28,'body',25,c['mute'])
def orphan(c):
    L=Loop(9); b=frame('orphan-tests','Finds test files that no CI job runs,','and says why. Published on npm.',c)
    cmd='npx orphan-tests'; y=124; f,gs,k,out,w=layout(cmd,'mono',25); x=68
    xs=[x+o[1] for o in out]+[x+w]
    b+=text('$',36,y,'mono',25,c['a'])
    b+=f'<defs><clipPath id="t"><rect {L.steps(xs,3,20)} x="{x-600}" y="90" width="{600+w:.1f}" height="50"/></clipPath></defs><g clip-path="url(#t)">{text(cmd,x,y,"mono",25,c["ink"])}</g>'
    pts=[(42+(i%47)*11.9,162+(i//47)*17) for i in range(94)]; pts=[(round(a,1),q) for a,q in pts]; bad=pts[70]
    good=[p for p in pts if p!=bad]
    for j in range(8): b+=dots([p for i,p in enumerate(good) if i%47//6==j],c['ok'],3.8,L.show(24+j*2))
    b+=f'<g {L.show(44)}>{dots([bad],c["warn"],5)}<circle cx="{bad[0]}" cy="{bad[1]}" r="12" fill="none" stroke="{c["warn"]}" stroke-width="3"/></g>'
    b+=f'<g {L.show(52)}>{text("Never run by CI (1)",36,236,"mono",23,c["warn"])}</g><g {L.show(56)}>{text("test/browser.spec.js",64,270,"mono",23,c["ink"])}</g>'
    b+=f'<g {L.show(60)}>{text("94 test files: 93 run in CI",36,318,"mono",23,c["mute"])}</g>'
    return svg(CW,CH,'orphan-tests: finds test files that no CI job runs. Example output from the dayjs project: 94 test files, 93 run in CI, 1 never runs.',L.css+GO,b,c)
def heal(c):
    L=Loop(9); b=frame('selfhealing-cicd','Watches live error rate after a deploy','and rolls back a bad one by itself.',c)
    base,th=300,206
    b+=f'<path d="M36 {base+16}H604" stroke="{c["edge"]}" stroke-width="2"/><path d="M36 {th}H604" stroke="{c["dim"]}" stroke-width="2" stroke-dasharray="7 7"/>'+text('error limit',36,th-12,'body',21,c['mute'])
    def ln(d,col,a,e): return f'<path {L.draw(a,e)} pathLength="1" d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    b+=ln('M36 298L70 294L104 299L138 293L172 297L206 294',c['ok'],3,20)
    b+=f'<g {L.show(20)}><path d="M206 {base+16}V120" stroke="{c["a"]}" stroke-width="2"/>{text("deploy",218,136,"body",23,c["a"])}</g>'
    b+=ln('M206 294C226 288 232 168 262 156L310 150L358 156L402 148',c['warn'],22,46)
    for i,(x,y) in enumerate([(262,156),(310,150),(358,156)]): b+=f'<circle {L.show(30+i*6)} cx="{x}" cy="{y}" r="9" fill="{c["bg"]}" stroke="{c["warn"]}" stroke-width="4"/>'
    b+=f'<g {L.show(47)}><path d="M402 {base+16}V120" stroke="{c["ok"]}" stroke-width="2"/>{text("rolled back",414,136,"head",23,c["ok"])}</g>'
    b+=ln('M402 148C426 158 432 286 462 294L496 298L530 293L566 297L604 294',c['ok'],50,68)
    return svg(CW,CH,'selfhealing-cicd: an error rate line rises above its limit after a deploy, three checks fail, and an automatic rollback brings it back down.',L.css+GO,b,c)
def editor(c):
    L=Loop(9); b=frame('realtime-doc-editor','Several people edit one document at once.','Built on CRDTs, with a live demo.',c)
    b+=f'<rect x="36" y="100" width="568" height="222" rx="10" fill="none" stroke="{c["edge"]}" stroke-width="2"/>'
    def typed(s,y,col,who,a,e,i):
        f,gs,k,out,w=layout(s,'head',42,-.4); x=64; xs=[x+o[1] for o in out]+[x+w]; k=L.steps(xs,a,e)
        tag=width(who,'body',20)+18
        return (f'<defs><clipPath id="c{i}"><rect {k} x="{x-700}" y="{y-60}" width="{700+w:.1f}" height="84"/></clipPath></defs><g clip-path="url(#c{i})">{text(s,x,y,"head",42,c["ink"],-.4)}</g>'
          f'<g {k}><path d="M{x+w+3:.1f} {y-40}V{y+10}" stroke="{col}" stroke-width="4"/><rect x="{x+w+3:.1f}" y="{y-62}" width="{tag:.1f}" height="28" rx="4" fill="{col}"/>{text(who,x+w+12,y-41,"body",20,c["bg"])}</g>')
    b+=typed('Two people typing.',186,c['a'],'You',4,48,1)+typed('Both edits survive.',282,c['warn'],'Teammate',10,58,2)
    return svg(CW,CH,'realtime-doc-editor: two cursors type into the same document at the same time and both edits survive.',L.css+GO,b,c)
def rag(c):
    L=Loop(9); b=frame('rag-codebase-qa','Answers questions about a codebase','and cites the file and line.',c)
    b+=text('How does Click parse command-line options?',36,130,'head',25,c['ink'],extra=L.show(3))
    b+=f'<path {L.draw(12,22)} pathLength="1" d="M46 148V176H70" fill="none" stroke="{c["dim"]}" stroke-width="3"/>'+text('src/click/parser.py',82,184,'mono',24,c['a'],extra=L.show(22))
    pts=[(48+(i%14)*24,232+(i//14)*28) for i in range(28)]
    for j in range(7): b+=dots(pts[j*4:j*4+4] if j<6 else pts[24:27],c['ok'],8,L.show(30+j*4))
    b+=f'<circle {L.show(60)} cx="{pts[27][0]}" cy="{pts[27][1]}" r="7" fill="none" stroke="{c["warn"]}" stroke-width="4"/>'
    b+=text('27 of 28',408,250,'big',40,c['ink'],-1,extra=L.show(64))+text('right file in top 3',408,280,'body',22,c['mute'],extra=L.show(64))
    return svg(CW,CH,'rag-codebase-qa: answers questions about a codebase and cites the file. The right file was in the top 3 results for 27 of 28 test questions.',L.css+GO,b,c)

PINK,VIO,CY='#ff5fa2','#9d7bff','#4de1ff'
N=dict(bg='#0c0d1a',edge='#2d3052',ink='#f4f3ff',mute='#a5a8cc',dim='#33365a',ok='#3df5a5',warn='#ffcb52',a=CY)
def chrome(w,title,c):
    d=''.join(f'<circle cx="{32+i*26}" cy="29" r="8" fill="{x}"/>' for i,x in enumerate(('#ff5f57','#febc2e','#28c840')))
    return f'<path d="M2 56H{w-2}" stroke="{c["edge"]}" stroke-width="2"/>{d}'+text(title,w/2-width(title,'mono',19)/2,36,'mono',19,c['mute'])
def donut(k,n,W=46,H=24):
    A=B=2*math.pi*k/n; A+=1; out=[[' ']*W for _ in range(H)]; z=[[0]*W for _ in range(H)]
    ca,sa,cb,sb=math.cos(A),math.sin(A),math.cos(B),math.sin(B)
    for ti in range(100):
        ct,st=math.cos(ti*.0628),math.sin(ti*.0628)
        for pi in range(320):
            cp,sp=math.cos(pi*.01963),math.sin(pi*.01963); h=ct+2; D=1/(sp*h*sa+st*ca+5); t=sp*h*ca-st*sa
            x=int(W/2+W*.64*D*(cp*h*cb-t*sb)); y=int(H/2+H*.64*D*(cp*h*sb+t*cb))
            L=int(8*((st*sa-sp*ct*ca)*cb-sp*ct*sa-st*ca-cp*ct*sb))
            if 0<=y<H and 0<=x<W and D>z[y][x]: z[y][x]=D; out[y][x]='.,-~:;=!*#$@'[max(L,0)]
    return [''.join(r) for r in out]
def neo(c):
    W,H=1200,690; n=60; secs=7.2
    css=(f'.f{{opacity:0;animation:f {secs}s step-end infinite}}.f0{{opacity:1}}@keyframes f{{0%{{opacity:1}}{100/n:.3f}%,100%{{opacity:0}}}}'
     '@keyframes in{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:none}}.l{animation:in .35s ease-out both}'
     '@keyframes bl{50%{opacity:0}}.cur{animation:bl 1s step-end infinite}text{font-family:"Cascadia Mono",Consolas,Menlo,"DejaVu Sans Mono",monospace;font-size:19px;font-weight:700;white-space:pre}')
    b=f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="40" y1="110" x2="520" y2="640"><stop stop-color="{PINK}"/><stop offset=".5" stop-color="{VIO}"/><stop offset="1" stop-color="{CY}"/></linearGradient></defs>'
    b+=chrome(W,'aadi@github: ~',c)+'<g fill="url(#g)">'
    cw=10.6
    for k in range(n):
        b+=f'<g class="f f{k}" style="animation-delay:{k*secs/n-secs:.2f}s">'
        for j,row in enumerate(donut(k,n)):
            t=row.strip()
            if not t: continue
            x=34+(len(row)-len(row.lstrip()))*cw
            b+=f'<text x="{x:.0f}" y="{118+j*22.5:.0f}" textLength="{len(t)*cw:.0f}">{t.replace(" ",chr(160))}</text>'
        b+='</g>'
    b+='</g>'; X=560
    rows=[('Role','Software Developer, Enlytical.ai'),('Base','New Delhi, India'),('Degree','B.Tech CSE, Shiv Nadar Univ.'),
      ('Uptime','on GitHub since 2022'),None,('Code','Python, TypeScript, SQL'),('Web','React, Node.js, FastAPI'),('Data','PostgreSQL, pgvector'),('Ops','Docker, Kubernetes, Actions'),('AI','RAG, local LLMs'),None,('Latest','npx orphan-tests')]
    b+=f'<g class="l" style="animation-delay:.2s">{text("Aadi Sharma",X-2,146,"big",68,"url(#h)",-1.5)}</g><defs><linearGradient id="h" gradientUnits="userSpaceOnUse" x1="{X}" y1="0" x2="{X+500}" y2="0"><stop stop-color="{PINK}"/><stop offset="1" stop-color="{CY}"/></linearGradient></defs>'
    y=200
    for i,r in enumerate(rows):
        if r is None: y+=16; continue
        b+=f'<g class="l" style="animation-delay:{.5+i*.13:.2f}s">{text(r[0],X,y,"mono",24,PINK if i<4 else VIO if i<10 else c["ok"])}{text(r[1],X+122,y,"mono",24,c["ink"])}</g>'; y+=37
    for i,col in enumerate((PINK,'#ff9166',c['warn'],c['ok'],CY,'#5b8cff',VIO,c['ink'])): b+=f'<rect class="l" style="animation-delay:{2.1+i*.06:.2f}s" x="{X+i*46}" y="{y-6}" width="38" height="22" rx="4" fill="{col}"/>'
    b+=text('$',X,y+58,'mono',24,c['ok'])+f'<rect class="cur" x="{X+26}" y="{y+37}" width="14" height="27" fill="{c["ink"]}"/>'
    return svg(W,H,'Terminal card for Aadi Sharma: software developer at Enlytical.ai in New Delhi. Python, TypeScript, SQL, React, Node.js, FastAPI, PostgreSQL, Docker, Kubernetes. Latest project: npx orphan-tests.',css,b,c)
G=dict(A='01110 10001 10001 11111 10001 10001 10001',D='11110 10001 10001 10001 10001 10001 11110',I='111 010 010 010 010 010 111',S='01111 10000 10000 01110 00001 00001 11110',H='10001 10001 10001 11111 10001 10001 10001',R='11110 10001 10001 11110 10100 10010 10001',M='10001 11011 10101 10101 10001 10001 10001')
def snake(c):
    from collections import deque
    W=1200; cols,rows=63,9; p=18; x0=(W-(cols-1)*p)/2; y0=86; H=int(y0+(rows-1)*p+30); food={}; x=1
    for ch in 'AADI SHARMA':
        if ch==' ': x+=3; continue
        g=G[ch].split()
        for r,l in enumerate(g):
            for q,v in enumerate(l):
                if v=='1': food[(x+q,r+1)]=1
        x+=len(g[0])+1
    assert x-1<=cols,x
    allf=set(food); left=set(food); path=[(0,0)]; LEN=9
    def go(goals):
        cur=path[-1]; block=set(path[-LEN:]); 
        for avoid in (block,{path[-2]} if len(path)>1 else set()):
            prev={cur:None}; dq=deque([cur])
            while dq:
                u=dq.popleft()
                if u in goals and u!=cur:
                    o=[]
                    while u!=cur: o.append(u); u=prev[u]
                    return o[::-1]
                for d in((1,0),(0,1),(0,-1),(-1,0)):
                    v=(u[0]+d[0],u[1]+d[1])
                    if 0<=v[0]<cols and 0<=v[1]<rows and v not in prev and v not in avoid: prev[v]=u; dq.append(v)
        raise SystemExit('stuck')
    eaten={}
    while left:
        # Finish the leftmost letters first, so the name disappears in order.
        m=min(q[0] for q in left)
        for s_ in go({q for q in left if q[0]<=m+4}):
            path.append(s_)
            if s_ in left: left.discard(s_); eaten[s_]=len(path)-1
    path+=go({(cols-1,rows-1)}) if path[-1]!=(cols-1,rows-1) else []
    path+=[(cols-1+i,rows-1) for i in range(1,LEN+4)]
    n=len(path)-1; secs=n*.045+2.5; end=n*.045/secs*100
    pos=lambda i:(round(x0+path[i][0]*p,1),round(y0+path[i][1]*p,1)); s0=pos(0); kf=''
    for i in range(n+1):
        if 0<i<n and path[i][0]*2==path[i-1][0]+path[i+1][0] and path[i][1]*2==path[i-1][1]+path[i+1][1]: continue
        q=pos(i); kf+=f'{i/n*end:.2f}%{{transform:translate({q[0]-s0[0]:.0f}px,{q[1]-s0[1]:.0f}px)}}'
    kf+=f'100%{{transform:translate({pos(n)[0]-s0[0]:.0f}px,{pos(n)[1]-s0[1]:.0f}px)}}'
    css=f'@keyframes s{{{kf}}}.s{{animation:s {secs:.2f}s linear infinite both}}.c{{animation-duration:{secs:.2f}s;animation-iteration-count:infinite}}'
    b=f'<defs><clipPath id="w"><rect x="2" y="58" width="{W-4}" height="{H-62}"/></clipPath></defs>'+chrome(W,'snake.exe',c)
    b+=''.join(f'<rect x="{x0+i*p-6.5:.1f}" y="{y0+j*p-6.5:.1f}" width="13" height="13" rx="3"/>' for i in range(cols) for j in range(rows) ).join((f'<g fill="#171930">','</g>'))
    def mix(t):
        a,z,u=((PINK,VIO,t*2) if t<.5 else (VIO,CY,t*2-1)); h=lambda q,i:int(q[i:i+2],16)
        return '#'+''.join(f'{int(h(a,i)+(h(z,i)-h(a,i))*u):02x}' for i in(1,3,5))
    times={}
    for q in sorted(allf):
        t=eaten[q]
        if t not in times: times[t]=1; css+=f'@keyframes e{t}{{0%,{t/n*end:.2f}%{{opacity:1}}{t/n*end+.3:.2f}%,97%{{opacity:0}}100%{{opacity:1}}}}'
        b+=f'<rect class="c" style="animation-name:e{t}" x="{x0+q[0]*p-6.5:.1f}" y="{y0+q[1]*p-6.5:.1f}" width="13" height="13" rx="3" fill="{mix(q[0]/cols)}"/>'
    b+='<g clip-path="url(#w)">'
    for i in range(LEN-1,-1,-1):
        z=16-i*.7; b+=f'<g class="s" style="animation-delay:{i*.045:.3f}s"><rect x="{s0[0]-z/2:.1f}" y="{s0[1]-z/2:.1f}" width="{z:.1f}" height="{z:.1f}" rx="{4 if i else 5}" fill="{c["ok"] if i else "#d8ffe9"}"/></g>'
    b+='</g>'; print('snake steps',n,'seconds',round(secs,1))
    return svg(W,H,'A snake game in which the snake eats the name Aadi Sharma, letter by letter.',css,b,c)

def guide(c):
    W,H=1200,96; cmd='ls ~/projects'; f,gs,k,out,w=layout(cmd,'mono',30); x=74
    xs=[x+o[1] for o in out]+[x+w]; L=Loop(12)
    b=text('$',40,60,'mono',30,c['ok'])+f'<defs><clipPath id="t"><rect {L.steps(xs,2,14)} x="{x-600}" y="20" width="{600+w:.1f}" height="60"/></clipPath></defs><g clip-path="url(#t)">{text(cmd,x,60,"mono",30,c["ink"])}</g>'
    t='Tap a card to open the code'; tw=width(t,'head',27)
    b+=text(t,1160-tw-150,58,'head',27,PINK)
    for i in range(3): b+=f'<path class="dn" style="animation-delay:{i*.18:.2f}s" d="M{1050+i*36} 40l12 13l12 -13" fill="none" stroke="{(PINK,VIO,CY)[i]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    css=L.css+'@keyframes dn{0%,100%{transform:none;opacity:.45}50%{transform:translateY(8px);opacity:1}}.dn{animation:dn 1.3s ease-in-out infinite}'
    return svg(W,H,'My projects. Tap a card to open the code.',css,b,c)
def hiro(c):
    W,H=1200,470; L=Loop(12)
    css=''
    b=button(W-36,38,c)+text('HIRO',44,94,'big',68,'url(#h)',-1)
    b+=f'<defs><linearGradient id="h" gradientUnits="userSpaceOnUse" x1="44" y1="0" x2="270" y2="0"><stop stop-color="{PINK}"/><stop offset="1" stop-color="{CY}"/></linearGradient></defs>'
    b+=text('A private AI agent that runs on your own',44,146,'body',27,c['mute'])+text('machine and learns from its mistakes.',44,182,'body',27,c['mute'])
    def bubble(y,s,col,at,x=44):
        w=width(s,'mono',22)+36
        return f'<g {L.show(at)}><rect x="{x}" y="{y}" width="{w:.0f}" height="48" rx="12" fill="none" stroke="{col}" stroke-width="2.5"/>{text(s,x+18,y+31,"mono",22,c["ink"])}</g>'
    b+=bubble(226,'you: that answer was wrong',PINK,4)+bubble(290,'hiro: noted, saving a lesson',c['ok'],18)+bubble(354,'next chat: recalls the lesson',CY,52)
    # The memory graph: links are drawn, then each idea lights up.
    N_={'mistake':(700,206,PINK),'lesson':(850,300,c['ok']),'facts':(690,382,VIO),'chats':(1010,190,VIO),'recall':(1050,350,CY),'sleep':(880,418,c['warn'])}
    E_=[('mistake','lesson',22,28),('chats','facts',28,34),('facts','lesson',32,38),('lesson','recall',44,50),('sleep','facts',36,42),('chats','recall',38,44),('sleep','recall',42,48)]
    for a,z,s0,s1 in E_: b+=f'<path {L.draw(s0,s1)} pathLength="1" d="M{N_[a][0]} {N_[a][1]}L{N_[z][0]} {N_[z][1]}" stroke="{c["dim"] if "lesson" not in(a,z) else c["ok"]}" stroke-width="3.5"/>'
    at=dict(mistake=8,lesson=26,facts=30,chats=24,recall=48,sleep=34)
    for i,(n,(x,y,col)) in enumerate(N_.items()):
        big=26 if n=='lesson' else 18
        b+=f'<g {L.show(at[n])}><circle class="pl" style="animation-delay:{i*.4:.1f}s" cx="{x}" cy="{y}" r="{big+12}" fill="{col}" opacity=".18"/><circle cx="{x}" cy="{y}" r="{big}" fill="{col}"/>{text(n,x+big+14,y+8,"head",24,c["ink"])}</g>'
    css=L.css+GO+'@keyframes pl{50%{transform:scale(1.35)}}.pl{transform-box:fill-box;transform-origin:center;animation:pl 2.4s ease-in-out infinite}'
    return svg(W,H,'HIRO, a private AI agent that runs on your own machine. You correct an answer, it saves a lesson, links it to what it knows, and recalls it in the next chat.',css,b,c)
os.makedirs('neon/assets',exist_ok=True)
for n_,fn in dict(terminal=neo,snake=snake,guide=guide,hiro=hiro,orphan=orphan,heal=heal,editor=editor,rag=rag).items():
    s_=fn(N); open(f'neon/assets/{n_}.svg','w',encoding='utf8',newline='\n').write(s_); print(n_,len(s_)//1024,'KB')
