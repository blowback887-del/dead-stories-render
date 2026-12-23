from ep import *
cv2.setNumThreads(1)
S=[]
for i,e in enumerate(E):
    d=e[2]-e[1]+e[3];a=T[i]
    for p in e[5]:S.append([a,a+d*p[7],p,i]);a+=d*p[7]
S[-1][1]=END-2.15
IM={};GL={}
def load(n):
    if n in IM:return
    I=cv2.imread(P(n));B=cv2.resize(I,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);B=cv2.addWeighted(B,1.2,cv2.GaussianBlur(B,(0,0),2),-.2,0);IM[n]=B
    if n in('final','silent','turn','book'):
        f=I.astype(int);m=((f[:,:,2]-np.maximum(f[:,:,1],f[:,:,0])>55)&(f[:,:,2]>90)).astype(np.uint8)
        H=I.shape[0];k,l,st,c=cv2.connectedComponentsWithStats(m);e=np.zeros(m.shape,np.float32)
        for j in range(1,k):
            if 3<st[j,4]<400 and {'final':(.37,.45),'silent':(.36,.5),'turn':(.28,.4),'book':(.24,.35)}[n][0]<c[j][1]/H<{'final':(.37,.45),'silent':(.36,.5),'turn':(.28,.4),'book':(.24,.35)}[n][1] and .3<c[j][0]/768<.7 and f[max(0,int(c[j][1])-14),int(c[j][0])].sum()<120:e[l==j]=1
        g=np.clip(cv2.GaussianBlur(e,(0,0),3)*1.6+cv2.GaussianBlur(e,(0,0),12)*4,0,1);GL[n]=cv2.resize(g,(384,672))
for s in S:load(s[2][0])
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32);VG=np.clip(1.04-.34*(((xx/OW-.5)*1.25)**2+((yy/OH-.45)*1.05)**2)*1.35,.5,1.0)
VG=cv2.merge([(VG*255).astype(np.uint8)]*3)
rng=np.random.default_rng(1);GR=[cv2.merge([cv2.resize(np.clip(rng.normal(5,2.5,(OH//2,OW//2)),0,40).astype(np.uint8),(OW,OH))]*3) for _ in range(6)]
F_=lambda z,w=700:(lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/'+LF,z))
LF=next(f for f in os.listdir('/usr/share/fonts/truetype/google-fonts') if f.startswith('Lora') and 'Italic' not in f)
def txt(s,z,cy,col):
    f=F_(z);im=Image.new('L',(OW,460));d=ImageDraw.Draw(im);L=s.split('\n')
    while max(d.textlength(l,font=f) for l in L)>OW-150:
        if len(L)==1:
            w=s.split();c=min(range(1,len(w)),key=lambda c:abs(d.textlength(' '.join(w[:c]),font=f)-d.textlength(' '.join(w[c:]),font=f)));L=[' '.join(w[:c]),' '.join(w[c:])]
        else:z-=4;f=F_(z)
    lh=z*1.22
    for j,l in enumerate(L):d.text((OW/2,230+(j-(len(L)-1)/2)*lh),l,font=f,fill=255,anchor='mm')
    a=np.array(im);sh=np.minimum(cv2.GaussianBlur(cv2.dilate(a,np.ones((13,13))),(0,0),5).astype(np.float32)*1.5,255)/255*.9
    return cy-230,a.astype(np.float32)[:,:,None]/255,sh[:,:,None],np.float32(col)
C=[]
for i,e in enumerate(E):
    if not e[4]:continue
    q=e[4].split('|');n=[len(x)+3 for x in q];d=e[2]-e[1];a=T[i]
    for j,x in enumerate(q):
        b=a+d*n[j]/sum(n);C.append([a,b+(min(.35,e[3]*.5) if j==len(q)-1 else 0),txt(x,74,1400,(150,214,255) if e[0]=='m' else (228,238,244))]);a=b
c0=T[ix('Считал')]
C+=[[c0+.5,c0+4.45,txt('52 + 10 = 62',96,250,(228,238,244))],[c0+2.3,c0+4.45,txt('89 − 62 = 27 лет',96,375,(70,80,235))]]
C.append([END-1.9,END-.1,txt('DEATH STORIES',104,960,(40,40,215))])
sm=lambda a:float(np.clip(a,0,1)**2*(3-2*np.clip(a,0,1)))
def frame(i):
    t=i/FPS;k=next((j for j,s in enumerate(S) if s[0]<=t<s[1]),None)
    if k is None:o=np.zeros((OH,OW,3),np.uint8)
    else:
        a,b,p,ei=S[k];n=p[0];u=(t-a)/(b-a);l=t-a;w=p[3]*(p[6]/p[3])**u;v=u if p[3]==p[6] else (p[3]-w)/(p[3]-p[6])
        x=p[1]+(p[4]-p[1])*v;y=p[2]+(p[5]-p[2])*v;I=IM[n];H0,W0=I.shape[:2];ww=w*W0;hh=ww*OH/OW
        cx=np.clip(x*W0,ww/2,W0-ww/2);cy=np.clip(y*H0,hh/2,H0-hh/2);z=OW/ww
        M=np.float32([[z,0,OW/2-cx*z],[0,z,OH/2-cy*z]]);o=cv2.warpAffine(I,M,(OW,OH),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        g=1.1+.035*np.sin(t*9.1)+.025*np.sin(t*14.7+1);same=k>0 and S[k-1][2][0]==n
        if k==0:g*=0 if l<.12 else (.75 if l<.2 else (0 if l<.42 else (.5 if l<.47 else sm((l-.6)/.35)*.9)))
        elif not same:g*=.12+.88*sm(l/.22)
        if k<len(S)-1 and S[k+1][2][0]!=n:g*=.25+.75*sm((b-t)/.14)
        if E[ei][4].startswith('Пятнадцать') and l<.5:g*=1+.18*np.sin(l*40)*np.exp(-l*6)
        if E[ei][4].startswith('Я искал') and l>3.15:g*=1.0+.35*np.exp(-(l-3.15)*4)
        if k==len(S)-1:g*=1-.25*u
        o=cv2.multiply(o,VG,scale=g/255)
        if n in GL:
            f=OW/4;Mg=np.float32([[z,0,(OW/2-cx*z)/4],[0,z,(OH/2-cy*z)/4]]);Mg[:,:2]*=(W0/384)/4
            q=cv2.warpAffine(GL[n],Mg,(OW//4,OH//4));h=(.55+.18*np.sin(t*4.2))*(1 if k else 2.2*sm((l-.05)/.1))
            if E[ei][0]=='L' or E[ei][4].startswith('Я искал'):h*=1.7
            r=cv2.resize((np.clip(q*h,0,1)*255).astype(np.uint8),(OW,OH));o=cv2.add(o,cv2.merge([cv2.convertScaleAbs(r,alpha=.08),cv2.convertScaleAbs(r,alpha=.1),r]))
        o=cv2.subtract(cv2.add(o,GR[i//2%6]),(5,5,5,0))
    for a,b,(y0,m,s,c) in C:
        if a<=t<b:
            A=sm((t-a)/.12)*sm((b-t)/.08);r=o[y0:y0+460].astype(np.float32);o[y0:y0+460]=(r*(1-s*A)*(1-m*A)+c*m*A).clip(0,255).astype(np.uint8)
    return o
NF=int(END*FPS)
if sys.argv[1]=='t':
    q=[cv2.resize(frame(int((s[0]+(s[1]-s[0])*.45)*FPS)),(216,384),interpolation=3) for s in S]+[cv2.resize(frame(int((END-1)*FPS)),(216,384))]
    while len(q)%27:q.append(q[0]*0)
    for h in range(len(q)//27):cv2.imwrite(f'/tmp/t{h}.jpg',cv2.vconcat([cv2.hconcat(q[27*h+j:27*h+j+9]) for j in(0,9,18)]))
    print(len(S),GL.keys(),[round(float(g.max()),2) for g in GL.values()])
else:
    h=int(sys.argv[1]);a,b=(0,NF//2) if h==0 else (NF//2,NF)
    e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','9M','-bufsize','18M','-threads','2','-pix_fmt','yuv420p',f'v{h}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b):e.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
    e.stdin.close();e.wait();open(f'done{h}','w').write('ok')
