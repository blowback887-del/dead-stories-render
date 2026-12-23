import cv2,numpy as np,subprocess,sys,wave
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/dead-stories-render/out/mini-deal/'
OW,OH,F=1920,1080,30;rng=np.random.default_rng(2)
FP=subprocess.check_output(['fc-match','-f','%{file}','serif:bold:lang=ru']).decode()
yy,xx=np.mgrid[0:270,0:480].astype(np.float32);xx/=480;yy/=270
sm=lambda a:float(np.clip(a,0,1)**2*(3-2*np.clip(a,0,1)))
sp=lambda x,y,r:np.clip(1-np.sqrt(((xx-x)*1.78)**2+(yy-y)**2)/r,0,1)**1.2
fl=lambda t:1+.045*np.sin(t*9.1)+.035*np.sin(t*14.7+1)+.025*np.sin(t*23+2)
def ig(t):
    for a,b,v in((.5,.58,.7),(.8,.86,.45),(1.2,1.27,.9)):
        if a<=t<b:return v
    return 0 if t<1.55 else sm((t-1.55)/.35)
def st(x,y,r=1.1,b=.35,g=1.25):return lambda t,l,u:(b+g*sp(x,y,r))*fl(t)
def port(t,l,u):return .15+1.45*sp(.5,.5,.95)*min(1,l/.06)
# длительность, картинка, (x,y,w) начало -> конец, свет, текст, задержка
Q=[
(6.0,'01-table',(690,390,1330),(690,350,1150),lambda t,l,u:.03+1.5*ig(l)*sp(.5,.42,1.4),"Раз в год я прихожу к этому человеку.",2.6),
(4.4,'02-man',(640,330,900),(620,300,780),st(.5,.45),"Мы играем в карты. На его жизнь.",.6),
(4.4,'03-death',(700,370,1080),(690,310,860),st(.5,.42),"Тридцать лет подряд он выигрывал.",.6),
(4.6,'04-duel',(672,384,1330),(672,400,1150),st(.5,.5,1.3),"И каждый раз я вставал и уходил.",.7),
(3.8,'05-hand',(560,420,1080),(640,430,960),st(.5,.5,1.0),"Он думал, что обманул Смерть.",.4),
(4.0,'06-win',(720,400,1180),(770,350,980),st(.6,.45),"Говорил: «Мне просто везёт».",.6),
(2.8,None,0,0,0,"Но я всегда беру плату.",.5),
(2.7,'07-wife',(660,390,980),(660,370,900),port,"Первый год. Жена.",0),
(2.3,'08-brother',(672,384,980),(672,360,900),port,"Пятый. Брат.",0),
(2.3,'09-friend',(655,384,980),(655,360,900),port,"Девятый. Лучший друг.",0),
(4.8,'10-wall',(672,400,1330),(672,440,1060),st(.5,.5,1.3,.4),"Он думал, это просто горе.",.9),
(1.0,None,0,0,0,None,0),
(3.8,'06-win',(800,330,640),(800,320,560),st(.5,.45,1.0),"Сегодня он снова выиграл.",.5),
(4.4,'11-daughter',(655,380,1250),(655,340,860),lambda t,l,u:.1+1.5*sp(.5,.48,1.)*sm(l/1.2),"Живой осталась только дочь.",1.3),
(4.6,'12-phone',(690,400,1250),(690,440,980),lambda t,l,u:.55+.75*sp(.5,.55,1.1),"И в доме зазвонил телефон.",1.7),
(3.8,'13-fear',(640,340,1060),(640,300,820),st(.45,.4,1.1),None,0),
(3.6,'14-door',(672,384,1330),(672,410,900),lambda t,l,u:(.45+.8*sp(.5,.5,1.2))*(1 if not .9<l<1.0 and not 1.15<l<1.2 else .12),None,0),
(1.0,None,0,0,0,None,0),
(5.0,'EYES',(787,372,820),(787,368,600),lambda t,l,u:.04+.8*sp(.5,.4,.6)*sm(u*1.6),"Ещё партию, Артур?",1.6),
(3.4,None,0,0,0,"DEATH STORIES",0)]
T0=np.cumsum([0]+[q[0] for q in Q]);END=T0[-1]
IM={q[1]:cv2.imread(D+q[1]+'.jpg') for q in Q if q[1] and q[1]!='EYES'}
S=cv2.imread('/mnt/user-data/uploads/d7ae571d-image.png')[:,:,:3];IM['EYES']=S
Y,X=np.mgrid[0:1024,0:1536];e=((S[:,:,2].astype(int)-S[:,:,1]>90)&(Y>335)&(Y<378)&(X>715)&(X<860)).astype(np.float32)
EL=cv2.GaussianBlur(e,(0,0),3)*.9+cv2.GaussianBlur(e,(0,0),14)*2.4
def txt(s):
    z,cy,k=(128,540,22) if s=="DEATH STORIES" else (70,935,0)
    f=ImageFont.truetype(FP,z);im=Image.new('L',(OW,OH));d=ImageDraw.Draw(im)
    if k:
        x=(OW-sum(d.textlength(c,font=f)+k for c in s)+k)/2
        for c in s:d.text((x,cy),c,font=f,fill=255,anchor='lm');x+=d.textlength(c,font=f)+k
    else:d.text((OW/2,cy),s,font=f,fill=255,anchor='mm')
    a=np.array(im);return a.astype(np.float32)/255,np.minimum(cv2.GaussianBlur(a,(0,0),15).astype(np.float32)*2,255)/255
TX={q[5]:txt(q[5]) for q in Q if q[5]}
G=[cv2.resize(rng.normal(0,4.5,(540,960)).astype(np.float32),(OW,OH)) for _ in range(8)]
def frame(i):
    t=i/F;n=int(np.searchsorted(T0,t+1e-6)-1);n=min(n,len(Q)-1);d,im,a,b,L,tx,td=Q[n];l=t-T0[n];u=l/d
    if not im:o=np.zeros((OH,OW,3),np.uint8)
    else:
        I=IM[im];h0,w0=I.shape[:2];w=a[2]*(b[2]/a[2])**u;v=(a[2]-w)/(a[2]-b[2]);h=w*9/16
        x=np.clip(a[0]+(b[0]-a[0])*v,w/2,w0-w/2);y=np.clip(a[1]+(b[1]-a[1])*v,h/2,h0-h/2);k=OW/w
        M=np.float32([[k,0,OW/2-x*k],[0,k,OH/2-y*k]]);o=cv2.warpAffine(I,M,(OW,OH),flags=cv2.INTER_CUBIC).astype(np.float32)
        lm=cv2.resize(np.clip(L(t,l,u),0,1.9).astype(np.float32),(OW,OH),interpolation=cv2.INTER_CUBIC)
        if L is not port and n and im!='EYES':lm*=sm(l/.4)
        o*=lm[:,:,None]
        if im=='EYES':
            q=(1+.2*np.sin(t*5))*(sm((l-.3)/.4)+1.2*sm((l-4.4)/.3));o+=cv2.warpAffine(EL,M,(OW,OH))[:,:,None]*np.float32([10,16,235])*q*.75
        o=np.clip(o+G[i//2%8][:,:,None],0,255).astype(np.uint8)
    if tx:
        m,s=TX[tx];A=sm((l-td)/(.08 if td==0 else .45))
        if td:A*=1-sm((l-d+.25)/.22)
        if tx=="DEATH STORIES":A*=1-sm((l-2.8)/.5)
        if A>0:
            B=(s*A*.85)[:,:,None];m=(m*A)[:,:,None];c=np.float32([40,40,215] if tx=="DEATH STORIES" else [222,234,242]);o=(o*(1-B)*(1-m)+c*m).clip(0,255).astype(np.uint8)
    return o
if sys.argv[1]=='t':
    q=[cv2.resize(frame(int((T0[n]+Q[n][0]*.72)*F)),(640,360),interpolation=3) for n in range(len(Q)) if Q[n][1]]
    while len(q)%4:q.append(q[0]*0)
    cv2.imwrite('c.jpg',cv2.vconcat([cv2.hconcat(q[j:j+4]) for j in range(0,len(q),4)]));print(END);sys.exit()
R=48000;N=int(END*R);t=np.arange(N)/R;a=np.zeros((N,2))
def add(at,x,g=1,p=0):
    i=int(at*R);m=min(len(x),N-i);a[i:i+m,0]+=x[:m]*g*(1-p);a[i:i+m,1]+=x[:m]*g*(1+p)
TT=lambda n:T0[n]
env=np.interp(t,[0,1.5,4,TT(6)-.1,TT(6),TT(7),TT(11)-.05,TT(11),TT(12),TT(14)-.4,TT(14),TT(15),TT(17)-.05,TT(17),TT(18),TT(19)-.1,TT(19),END],[0,.35,.65,.85,.3,.8,1.1,0,.5,.8,.12,.5,1.2,0,.5,1.1,.25,0])
for c,fr in((0,(49,73.6,98.3)),(1,(49.2,73.4,98))):a[:,c]+=.055*env*sum(np.sin(2*np.pi*f*t)/(j+1) for j,f in enumerate(fr))*(1+.25*np.sin(2*np.pi*.13*t+c))
z=np.fft.rfft(rng.normal(0,1,N));f=np.fft.rfftfreq(N,1/R);w=np.fft.irfft(z*np.exp(-((f-260)/190)**2),N);w/=w.std();a+=(w*.012*env)[:,None]
xs=lambda d:np.arange(int(d*R))/R
hit=(lambda x:np.sin(2*np.pi*(36*x+58*(1-np.exp(-x*14))/14))*np.exp(-x*3.6)*np.minimum(x*300,1))(xs(1.6))
beat=(lambda x:np.sin(2*np.pi*(46*x+1.6*(1-np.exp(-x*30))))*np.exp(-x*15)*np.minimum(x*200,1))(xs(.32))
click=lambda:rng.normal(0,1,2400)*np.exp(-xs(.05)*160)
card=lambda:np.diff(rng.normal(0,1,int(.16*R)+1))*np.sin(np.pi*xs(.16)/.16)**2
def ring(d=1.5):
    x=xs(d+.6);e=np.where(x<d,1,np.exp(-(x-d)*9));s=sum(g*np.sin(2*np.pi*q*x) for q,g in((1050,1),(1320,.8),(2140,.35),(2790,.2)));return s*e*(.55+.45*np.abs(np.sin(2*np.pi*11*x)))*np.minimum(x*200,1)
for c in(.5,.8,1.2,1.55):add(c,click(),.10,.3)
def beats(a0,b0,s,g):
    for c in np.arange(a0,b0,s):add(c,beat,g);add(c+.27,beat,g*.65)
beats(6.2,TT(6)-.6,1.2,.24);beats(TT(10)+.3,TT(11)-.5,1.1,.28);beats(TT(12)+.3,TT(14)-.8,1.0,.3);beats(TT(15)+.4,TT(17)-.3,.72,.38);beats(TT(18)+.4,TT(19)-.3,1.0,.34)
add(TT(4)+.5,card(),.07,.2)
for n,g in((6,.35),(7,.6),(8,.62),(9,.68),(16,.5),(19,.75)):add(TT(n),hit,g)
add(TT(14)+.35,ring(),.05,-.2);add(TT(14)+3.0,ring(),.055,-.2);add(TT(15)+1.2,ring(),.032,-.3)
a=np.tanh(a*1.25);a/=abs(a).max();a*=.8
with wave.open('c.wav','wb') as W_:W_.setnchannels(2);W_.setsampwidth(2);W_.setframerate(R);W_.writeframes((a*32767).astype('<i2').tobytes())
e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i','c.wav','-af','loudnorm=I=-17:TP=-2','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','21','-maxrate','10M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','Death Stories - The Deal mini.mp4'],stdin=subprocess.PIPE)
for i in range(int(END*F)):e.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
e.stdin.close();e.wait()
