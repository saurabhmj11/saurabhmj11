"""Draws assets/studio.svg from public GitHub activity. Run by .github/workflows/studio.yml."""
import json,os,random,sys,urllib.request,urllib.error
from datetime import datetime,timedelta,timezone
from xml.sax.saxutils import escape
USER='saurabhmj11'
NOW=datetime.fromisoformat(os.environ['STUDIO_NOW']) if os.environ.get('STUDIO_NOW') else datetime.now(timezone.utc)
IST=NOW.astimezone(timezone(timedelta(hours=5,minutes=30)))

def api(url):
    h={'Accept':'application/vnd.github+json','User-Agent':'profile-studio'}
    if os.environ.get('GITHUB_TOKEN'): h['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+url,headers=h),timeout=30) as r: return json.load(r)

def fetch():
    repos=api(f'/users/{USER}/repos?type=owner&sort=pushed&per_page=30')
    repos=[r for r in repos if not r['fork'] and not r['private'] and r['name']!=USER][:12]
    since=(NOW-timedelta(days=56)).strftime('%Y-%m-%dT%H:%M:%SZ')
    out=[]
    for r in repos:
        for page in range(1,4):
            try: batch=api(f"/repos/{USER}/{r['name']}/commits?since={since}&per_page=100&page={page}")
            except urllib.error.HTTPError as e:
                if e.code==409: break   # empty repository
                raise
            out+=[{'repo':r['name'],'msg':(c['commit']['message'].splitlines() or [''])[0],'date':c['commit']['author']['date']} for c in batch if len(c["parents"])<2 and (c["author"] or {}).get("login")==USER]
            if len(batch)<100: break
    return {'repos':[r['name'] for r in repos[:4]],'commits':out}

data=json.load(open(sys.argv[1],encoding='utf-8')) if len(sys.argv)>1 else fetch()
commits=sorted(data['commits'],key=lambda c:c['date'],reverse=True)
def age(c): return (NOW-datetime.fromisoformat(c['date'].replace('Z','+00:00'))).total_seconds()/86400
weeks=[sum(1 for c in commits if 7*i<=max(age(c),0)<7*(i+1)) for i in range(7,-1,-1)]
idle=age(commits[0]) if commits else 99
mood='awake' if idle<1 else 'resting' if idle<3 else 'asleep'
PHASE='morning' if 5<=IST.hour<11 else 'day' if 11<=IST.hour<16 else 'sunset' if 16<=IST.hour<19 else 'night'
SKY={'morning':('#6fa8dc','#ffd2b0'),'day':('#3f8ed8','#bfe3ff'),'sunset':('#4b2a6b','#ff9d5c'),'night':('#070b22','#33296b')}[PHASE]
def clip(t,n): return t if len(t)<=n else t[:n-1]+'…'
def text(x,y,t,fill,size=12.5,extra=''):
    t=''.join(ch for ch in t if ch.isprintable())
    return f'<text x="{x}" y="{y}" font-family="ui-monospace,Consolas,monospace" font-size="{size}" fill="{fill}" {extra}>{escape(t)}</text>'

random.seed(11)
R=random.randint
def rect(x,y,w,h,f,extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" {extra}/>'
def path(d,f='none',extra=''): return f'<path d="{d}" fill="{f}" {extra}/>'
def tw(): return f'class="t" style="animation-delay:{random.random()*3:.1f}s"'
def windows(x,top,w,bottom,col,p):
    o=[]
    for yy in range(top+8,bottom-6,11):
        for xx in range(x+5,x+w-6,9):
            if random.random()<p: o.append(rect(xx,yy,3,5,col,tw() if random.random()<.12 else ''))
    return ''.join(o)
def blocks(col,light,p,lo,hi):
    o=[];x=30
    while x<1170:
        w=R(30,62);h=R(lo,hi);o.append(rect(x,350-h,w,h,col)+(windows(x,350-h,w,350,light,p) if p else ''));x+=w+R(2,12)
    return ''.join(o)
def label(city,time=PHASE): return f'<g font-family="ui-monospace,Consolas,monospace"><rect x="56" y="46" width="300" height="34" rx="17" fill="#000" opacity=".45"/><circle class="t" cx="76" cy="63" r="5" fill="#5eead4"/><text x="92" y="69" font-size="15" fill="#fff">{city} · India {time}</text></g>'

# San Francisco, morning
sf=[path('M30 300Q180 190 330 270Q460 215 600 290Q800 220 1000 285Q1090 250 1170 270V360H30Z','#8a6f8f'),
 blocks('#5a4a6e','#ffe3a3',.06,30,90),
 path('M800 350L842 105L884 350Z','#3f3558'),path('M842 105V75',extra='stroke="#3f3558" stroke-width="4"'),
 path('M912 350V150Q912 112 938 112Q964 112 964 150V350Z','#4b3f66')+windows(912,135,52,350,'#ffe3a3',.2),
 rect(30,318,1140,42,'#5b7fa6')]
# Golden Gate
g='#c8432b'
for tx in (170,470):
    sf+=[rect(tx,110,12,225,g),rect(tx+30,110,12,225,g)]+[rect(tx,yy,42,9,g) for yy in (118,165,215,265)]
sf.append(path('M30 270Q110 245 176 112Q330 345 476 112Q560 260 660 292M212 112Q350 335 506 112',extra=f'stroke="{g}" stroke-width="4"'))
for x in range(60,660,22):
    if 176<x<506: y=int(112+4*((x-176)/300)*(1-(x-176)/300)*117)
    else: y=270
    sf.append(path(f'M{x} {y}V300',extra=f'stroke="{g}" stroke-width="1.5"'))
sf.append(rect(30,298,660,9,g))
sf+=[f'<ellipse class="fog" cx="{x}" cy="{y}" rx="{r}" ry="20" fill="#fff" opacity=".28"/>' for x,y,r in ((220,285,190),(640,300,230),(1000,270,180))]
sf.append(label('SAN FRANCISCO'))

# Dubai, sunset
db=[blocks('#6b3450','#ffd27a',.08,28,85)]
c='#3a1d3a'
# Burj Khalifa
x=600
for w,top in ((74,270),(56,225),(42,185),(30,148),(20,115),(10,85)):
    db.append(rect(x-w//2,top,w,350-top,c))
db+=[path('M600 85V40',extra=f'stroke="{c}" stroke-width="4"'),windows(575,150,50,345,'#ffd27a',.3),'<circle class="t" cx="600" cy="40" r="3" fill="#ff5a5a"/>']
# Burj Al Arab
db+=[path('M290 350V70Q405 150 392 350Z','#f3e3d3'),path('M290 350V55',extra=f'stroke="{c}" stroke-width="7"'),path('M290 130h74M290 190h92M290 250h101',extra='stroke="#c9a9a0" stroke-width="4"')]
# Emirates towers
for tx,top in ((960,120),(1032,160)):
    db.append(path(f'M{tx} 350V{top+40}L{tx+52} {top}V350Z',c)+windows(tx,top+45,52,345,'#ffd27a',.25))
db.append(path('M30 340Q250 300 480 338T900 330T1170 325V360H30Z','#c9774a'))
for px in (380,640,720):
    db.append(path(f'M{px} 345Q{px+8} 310 {px+2} 280',extra='stroke="#2b1428" stroke-width="6"')+path(f'M{px+2} 280q-28-14-44 8q22-6 44-8q-14-28-40-22q22 4 40 22q14-30 42-20q-24 2-42 20q28-10 42 14q-22-12-42-14Z','#2b1428'))
db.append(label('DUBAI'))

# New York, night
ny=[blocks('#1b2350','#ffcf6e',.25,50,150)]
c='#0c1028'
# Empire State
ny+=[rect(226,170,90,180,c),rect(242,135,58,40,c),rect(256,105,30,32,c),path('M271 105V42',extra=f'stroke="{c}" stroke-width="5"'),windows(226,172,90,350,'#ffcf6e',.4),rect(256,108,30,6,'#8b7cf6'),rect(242,138,58,6,'#8b7cf6')]
# Chrysler
ny+=[rect(440,160,56,190,c),path('M440 162Q442 118 468 92Q494 118 496 162Z','#c9d1d9'),path('M468 92V52',extra='stroke="#c9d1d9" stroke-width="3"'),path('M448 150q20-30 40 0M453 132q15-24 30 0M459 116q9-16 18 0',extra=f'stroke="{c}" stroke-width="3"'),windows(440,165,56,350,'#ffcf6e',.4)]
# One WTC
ny+=[path('M850 350L864 92H906L920 350Z','#16204a'),path('M885 92V36',extra='stroke="#c9d1d9" stroke-width="3"'),windows(866,100,40,345,'#9fd8ff',.45),'<circle class="t" cx="885" cy="36" r="3" fill="#ff5a5a"/>']
ny.append(rect(30,330,1140,30,'#0a1230'))
ny+=[rect(R(40,1150),R(334,354),R(10,34),2,'#ffcf6e','opacity=".5" '+tw()) for _ in range(45)]
ny.append(label('NEW YORK'))

sky=[rect(30,30,1140,330,'url(#sky)')]
if PHASE=='night':
    sky+=[f'<circle cx="{R(40,1160)}" cy="{R(38,180)}" r="{random.choice([1,1.4,1.9])}" fill="#fff" {tw()}/>' for _ in range(70)]
    sky.append(f'<circle cx="1080" cy="85" r="28" fill="#f6ecc8"/><circle cx="1068" cy="77" r="26" fill="{SKY[0]}"/>')
else:
    sx,sy,col={'morning':(930,190,'#ffe3a3'),'day':(1050,90,'#fff6cf'),'sunset':(470,200,'#ffd27a')}[PHASE]
    sky.append(f'<circle cx="{sx}" cy="{sy}" r="46" fill="{col}"/>')

def layer(n,body): return f'<g class="c c{n}">{"".join(body) if isinstance(body,list) else body}</g>'
def cyc(f): return ''.join(layer(i,f(col)) for i,col in enumerate(('#ff9a62','#ffc24b','#7c6cff')))

S=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 560" role="img" aria-label="A developer at a multi-screen desk with ambient lighting, facing a skyline that changes between San Francisco, Dubai and New York">
<style>
.c{animation:cyc 24s linear infinite}.c1,.c2{opacity:0}.c1{animation-delay:-16s}.c2{animation-delay:-8s}
@keyframes cyc{0%,27.3%{opacity:1}33.3%,94%{opacity:0}100%{opacity:1}}
.t{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.2}}
.fog{animation:fog 14s ease-in-out infinite alternate}@keyframes fog{to{transform:translateX(70px)}}
.ln{animation:type 9s steps(24) infinite;transform-box:fill-box;transform-origin:left}@keyframes type{0%{transform:scaleX(0)}25%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}}
.bar{animation:bar 1.8s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:bottom}@keyframes bar{to{transform:scaleY(.35)}}
.flow{stroke-dasharray:5 7;animation:flow .9s linear infinite}@keyframes flow{to{stroke-dashoffset:-24}}
.tail{animation:sway 3.6s ease-in-out infinite alternate;transform-origin:338px 446px}@keyframes sway{from{transform:rotate(-4deg)}to{transform:rotate(5deg)}}
.blink{animation:blink 5s infinite;transform-box:fill-box;transform-origin:center}@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%,97%{transform:scaleY(.08)}}
.breathe{animation:breathe 4s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}@keyframes breathe{50%{transform:scaleY(1.05)}}
.hand{animation:tap .34s ease-in-out infinite alternate}@keyframes tap{to{transform:translateY(-4px)}}
.bob{animation:bob 2.4s ease-in-out infinite}@keyframes bob{50%{transform:translateY(3px)}}
.st{animation:steam 3.2s ease-in-out infinite;opacity:0}@keyframes steam{40%{opacity:.6}100%{opacity:0;transform:translateY(-22px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>
<defs>
<linearGradient id="fur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2a654"/><stop offset="1" stop-color="#cf7a2e"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="SKY0"/><stop offset="1" stop-color="SKY1"/></linearGradient>''']
S[0]=S[0].replace('SKY0',SKY[0]).replace('SKY1',SKY[1])
for i,col in enumerate(('#ff9a62','#ffc24b','#7c6cff')):
    S.append(f'<radialGradient id="g{i}"><stop offset="0" stop-color="{col}" stop-opacity=".75"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
S.append('<clipPath id="win"><rect x="30" y="30" width="1140" height="330" rx="8"/></clipPath><clipPath id="all"><rect width="1200" height="560" rx="18"/></clipPath></defs><g clip-path="url(#all)">')
S.append(rect(0,0,1200,560,'#10131f'))
S.append('<g clip-path="url(#win)">'+''.join(sky)+layer(0,sf)+layer(1,db)+layer(2,ny)+'</g>')
S.append('<g stroke="#1c2133" fill="none"><rect x="30" y="30" width="1140" height="330" rx="8" stroke-width="12"/><path d="M410 30V360M790 30V360" stroke-width="7"/></g>')
# ambient glow behind screens + ceiling strip
S.append(''.join(layer(i,f'<ellipse cx="600" cy="350" rx="520" ry="150" fill="url(#g{i})"/>') for i in range(3)))
S.append(cyc(lambda c:rect(30,6,1140,5,c,'rx="2.5"')))
def screen(x,y,w,h): return rect(x,y,w,h,'#0b0e14',f'rx="10" stroke="#2b3247" stroke-width="5"')
def code(x,y,n,mx,d=0):
    cols=['#f5a623','#5eead4','#c9d1d9','#8b7cf6','#e56b6f']
    return ''.join(rect(x+random.choice([0,12,24]),y+i*16,R(30,mx),6,cols[i%5],f'class="ln" rx="3" style="animation-delay:{d+i*.45:.2f}s"') for i in range(n))
# vertical monitor (left): repositories in progress
S.append(rect(188,420,14,45,'#2b3247')+screen(130,215,130,210)+text(142,236,'working on','#8b95a7',11))
names=data['repos'][:4]
for i,n in enumerate(names):
    y=262+i*44; c=('#f5a623','#5eead4','#8b7cf6','#e56b6f')[i]
    if i<len(names)-1: S.append(path(f'M150 {y}v44',extra=f'class="flow" stroke="{c}" stroke-width="2"'))
    S.append(f'<circle class="t" cx="150" cy="{y}" r="7" fill="{c}" style="animation-delay:{i*.5}s"/>'+text(164,y+4,clip(n,14),'#e8ecf4',11))
# wide monitor (centre): latest commits
S.append(rect(588,420,24,40,'#2b3247')+rect(540,452,120,9,'#2b3247','rx="4"'))
S.append(screen(385,230,430,195)+text(400,250,'$ git log --latest','#8b95a7',11))
shown=[];seen=set()
for c in commits:
    if (c['repo'],c['msg']) not in seen: seen.add((c['repo'],c['msg'])); shown.append(c)
for i,c in enumerate(shown[:4]):
    repo=clip(c['repo'],16)
    S.append(text(400,269+i*16,repo,'#5eead4')+text(400+(len(repo)+1)*7,269+i*16,clip(c['msg'],max(10,54-len(repo))),'#e8ecf4'))
if not shown: S.append(text(400,269,'quiet lately. back soon.','#e8ecf4'))
S.append(code(402,340,5,100)+code(668,340,5,100,2))
# small monitor
S.append(screen(268,290,108,135)+code(280,306,7,60,1))
# right monitor: commits per week, oldest to newest
S.append(rect(893,420,14,40,'#2b3247')+screen(828,245,145,180))
top=max(weeks) or 1
S+=[rect(842+i*16,340-max(10 if n else 3,80*n//top),10,max(10 if n else 3,80*n//top),'#8b7cf6' if i<7 else '#5eead4',f'class="bar" style="animation-delay:{i*.2:.1f}s"') for i,n in enumerate(weeks)]
S.append(text(842,372,str(weeks[-1]),'#f5a623',26)+text(842,390,'commits, 7 days','#c9d1d9',11)+text(842,408,'8 week trend','#8b95a7',11))
# laptop (aluminium, mac style)
S.append(screen(992,330,150,105)+path('M970 446h194l-8 12H978Z','#c4cad6')+rect(1044,446,46,4,'#98a0b0','rx="2"'))
S.append(rect(1002,340,130,85,'#1b2140')+''.join(f'<circle cx="{1012+i*9}" cy="348" r="3" fill="{c}"/>' for i,c in enumerate(('#ff5f57','#febc2e','#28c840')))+code(1010,360,4,75,3))
# desk + LED underglow
S.append(rect(0,458,1200,20,'#3a2f3f')+rect(0,478,1200,82,'#151320'))
S.append(cyc(lambda c:rect(40,479,1120,5,c)+rect(40,484,1120,34,c,'opacity=".14"')))
# phone, keyboard, chai, plant, cat
S.append(rect(930,440,30,18,'#0b0e14','rx="4" stroke="#8b95a7"'))
S.append(rect(470,448,250,12,'#232838','rx="4"')+cyc(lambda c:rect(476,458,238,3,c))+rect(736,446,26,14,'#c4cad6','rx="7"'))
def steam(x,y): return ''.join(path(f'M{x+i*9} {y}q-8-9 0-17t0-17',extra=f'class="st" stroke="#fff" stroke-width="2.5" stroke-linecap="round" style="animation-delay:{i*.7}s"') for i in range(3))
# chai in a ribbed glass, in the morning
chai=(rect(756,452,62,7,'#e8ecf4','rx="3.5"')+path('M766 414h42l-6 38h-30z','#dbe7f3','opacity=".35"')
 +path('M769 424h36l-4 27h-28z','#c07a3e')+path('M769 424h36l-.7 5h-34.6z','#e3b075')
 +path('M775 416l3 34M787 416v34M799 416l-3 34',extra='stroke="#fff" stroke-width="1.5" opacity=".35"')+steam(778,406))
# coffee mug with latte art, later in the day
coffee=(rect(752,452,70,7,'#2b3247','rx="3.5"')+path('M806 420q22 0 18 14t-22 12',extra='stroke="#e8ecf4" stroke-width="6"')
 +path('M762 412h48v28q0 12-12 12h-24q-12 0-12-12z','#e8ecf4')+'<ellipse cx="786" cy="412" rx="24" ry="6" fill="#f4f6fa"/><ellipse cx="786" cy="413" rx="20" ry="4" fill="#5a3418"/>'
 +path('M786 416q-12-3-7-5t7 1q2-3 7-1t-7 5','#e9cfa8')+steam(777,398))
drink=chai if PHASE=='morning' else coffee
S.append('<g transform="translate(18 0)">'+drink+'</g>')
def mug(x,col): return (path(f'M{x+22} 438q12 0 9 8t-11 7',extra=f'stroke="{col}" stroke-width="4"')+path(f'M{x} 434h24v17q0 7-7 7h-10q-7 0-7-7z',col)+f'<ellipse cx="{x+12}" cy="434" rx="12" ry="3" fill="#5a3418"/>')
for i in range(min(3,weeks[-1]//10)): S.append(mug((846,884,962)[i],('#f5a623','#5eead4','#e56b6f')[i]))
S.append(path('M52 458l-5-36h40l-5 36z','#b5651d')+path('M67 422c-28-8-32-34-28-40 20 2 32 20 28 40 2-28 18-46 36-44 0 24-12 42-36 44z','#4f9d69'))
if mood=='asleep':
    # curled up asleep
    fur,dark,pale='url(#fur)','#a9561f','#fbe6cc'
    cat=['<ellipse cx="312" cy="459" rx="66" ry="5" fill="#000" opacity=".35"/><g class="breathe">']
    cat.append(path('M262 458C254 424 286 406 322 408C360 410 380 434 372 458Z',fur))
    cat.append(path('M320 411q-4 12 2 20M342 416q-6 10-2 20M360 429q-10 6-8 16',extra=f'stroke="{dark}" stroke-width="4" stroke-linecap="round"'))
    cat.append('</g>'+path('M370 448C372 462 336 462 300 456',extra='stroke="#d9802f" stroke-width="13" stroke-linecap="round"'))
    cat.append(path('M252 436L250 412Q264 416 272 426ZM296 426Q306 414 316 414L312 438Z',fur))
    cat.append('<ellipse cx="282" cy="441" rx="31" ry="20" fill="url(#fur)"/><ellipse cx="282" cy="450" rx="15" ry="8" fill="#fbe6cc"/>')
    cat.append(path('M264 439q6 5 12 0M289 439q6 5 12 0',extra='stroke="#3a2418" stroke-width="2" stroke-linecap="round"')+path('M279 446h6l-3 3z','#d9776f'))
    S.append('<g transform="translate(14 0)">'+''.join(cat)+'</g>')
    S+=[text(318+i*13,404-i*16,'z','#e8ecf4',13+i*3,f'class="st" style="animation-delay:{i}s"') for i in range(3)]
else:
    # ginger tabby sitting on the desk
    fur,dark,pale='url(#fur)','#a9561f','#fbe6cc'
    cat=['<ellipse cx="312" cy="459" rx="56" ry="5" fill="#000" opacity=".35"/>']
    # tail hangs over the desk edge and sways
    cat.append('<g class="tail">'+path('M338 446C372 446 378 466 368 486C360 503 372 518 386 510',extra='stroke="#d9802f" stroke-width="13" stroke-linecap="round"')+path('M368 468l9 4M362 488l11 3M368 505l5 9',extra=f'stroke="{dark}" stroke-width="4" stroke-linecap="round"')+'</g>')
    cat.append(path('M290 396C272 410 268 432 272 446C274 456 284 459 296 459H338C360 459 362 434 350 416C340 400 326 392 312 390Z',fur))
    cat.append(path('M338 420C316 422 308 446 322 458H342C354 452 356 430 338 420Z','#e8933f'))
    cat.append(path('M292 402C280 418 280 440 290 456C300 450 308 430 306 406Z',pale))
    cat.append(path('M345 412q-12 2-18 10M354 426q-12 0-20 8M355 441q-10-2-18 4M328 398q-8 4-10 12',extra=f'stroke="{dark}" stroke-width="4" stroke-linecap="round"'))
    cat.append(path('M283 424C282 438 282 448 283 455M304 424C304 440 305 448 304 455',extra='stroke="#e8933f" stroke-width="13" stroke-linecap="round"'))
    cat+=[f'<ellipse cx="{x}" cy="455" rx="10" ry="5.5" fill="{pale}"/>'+path(f'M{x-3} 453v6M{x+3} 453v6',extra='stroke="#c99a72" stroke-width="1"') for x in (282,305)]
    # head
    cat.append(path('M269 372L266 339Q280 345 290 358Z',fur)+path('M323 372L326 339Q312 345 302 358Z',fur))
    cat.append(path('M271 364L270 347Q278 351 284 359ZM321 364L322 347Q314 351 308 359Z','#e8a095'))
    cat.append(path('M296 353C276 353 264 366 264 381C264 390 268 395 264 398C272 399 274 405 296 407C318 405 320 399 328 398C324 395 328 390 328 381C328 366 316 353 296 353Z',fur))
    cat.append(path('M296 356v13M286 358l3 10M306 358l-3 10M267 385l12 2M325 385l-12 2',extra=f'stroke="{dark}" stroke-width="3" stroke-linecap="round"'))
    cat.append(path('M296 385C284 385 276 396 284 401Q290 406 296 399Q302 406 308 401C316 396 308 385 296 385Z',pale))
    eyes=''
    for x in (282,310):
        eyes+=f'<ellipse cx="{x}" cy="378" rx="7.5" ry="6.5" fill="#b9d65c" stroke="#5a2e12" stroke-width="1.5"/><ellipse cx="{x}" cy="378" rx="2.4" ry="5.5" fill="#14100c"/><circle cx="{x-2}" cy="375.5" r="1.7" fill="#fff"/>'
    if mood=='resting': eyes=path('M275 378q7 6 14 0M303 378q7 6 14 0',extra='stroke="#3a2418" stroke-width="2" stroke-linecap="round"')
    cat.append('<g class="blink">'+eyes+'</g>')
    cat.append(path('M292 389h8l-4 5z','#d9776f')+path('M296 394v4q-4 5-9 2M296 398q4 5 9 2',extra='stroke="#7a4326" stroke-width="1.4" stroke-linecap="round"'))
    cat.append(path('M281 394l-28-5M281 398l-28 2M282 401l-24 9M311 394l28-5M311 398l28 2M310 401l24 9',extra='stroke="#fff" stroke-width="1" opacity=".75"'))
    S.append('<g transform="translate(14 0)">'+''.join(cat)+'</g>')
# person
S.append('<g class="hand"><ellipse cx="515" cy="448" rx="20" ry="9" fill="#c68a65"/></g><g class="hand" style="animation-delay:.17s"><ellipse cx="685" cy="448" rx="20" ry="9" fill="#c68a65"/></g>')
S.append(path('M505 560v-62q0-65 70-78h50q70 13 70 78v62z','#31486b')+path('M522 480q-32-8-10-32M678 480q32-8 10-32',extra='stroke="#31486b" stroke-width="28" stroke-linecap="round"'))
S.append('<g class="bob">'+rect(586,388,28,36,'#c68a65')+'<circle cx="600" cy="366" r="40" fill="#1b1411"/>'+path('M556 368a44 44 0 0 1 88 0',extra='stroke="#e8ecf4" stroke-width="8"')+cyc(lambda c:rect(546,354,20,36,c,'rx="9"')+rect(634,354,20,36,c,'rx="9"'))+'</g>')
S.append(rect(522,492,156,100,'#0b0e17','rx="28" stroke="#2b3247" stroke-width="3"'))
S.append('</g></svg>')
open('assets/studio.svg','w',encoding='utf-8',newline='\n').write(''.join(S))

