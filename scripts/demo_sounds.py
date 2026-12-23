import subprocess,numpy as np,json
R=48000;B='/home/claude/dead-stories-render/sounds/'
def L(p,ch=1):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',B+p,'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'<f4');return a if ch==1 else a.reshape(-1,2)
rng=np.random.default_rng(1);n=int(1.6*R);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/R*4.2)[:,None];ir=np.apply_along_axis(lambda x:np.convolve(x,np.ones(14)/14,'same'),0,ir);ir/=np.sqrt((ir**2).sum(0))
D=84;N=D*R;dry=np.zeros((N,2));wet=np.zeros((N,2))
def put(p,at,g=1,pan=0,rv=.18,cut=None,fi=0,fo=0,skip=0):
    y=L(p)[int(skip*R):].copy()
    if cut:y=y[:int(cut*R)]
    if fi:k=min(len(y),int(fi*R));y[:k]*=np.linspace(0,1,k)
    if fo:k=min(len(y),int(fo*R));y[-k:]*=np.linspace(1,0,k)
    i=int(at*R);y=y[:N-i];s=np.stack([y*np.sqrt((1-pan)/2),y*np.sqrt((1+pan)/2)],1)*1.41*g;dry[i:i+len(y)]+=s;wet[i:i+len(y)]+=s*rv
def bed(p,a,b,g,pan=0,fi=2,fo=2):
    y=L(p);d=int((b-a)*R);x=int(1*R);o=y
    while len(o)<d:
        w=np.linspace(0,1,x);o=np.concatenate([o[:-x],o[-x:]*(1-w)+y[:x]*w,y[x:]])
    o=o[:d].copy();o[:int(fi*R)]*=np.linspace(0,1,int(fi*R));o[-int(fo*R):]*=np.linspace(1,0,int(fo*R));i=int(a*R)
    dry[i:i+d,0]+=o*g*np.sqrt(1-pan);dry[i:i+d,1]+=o*g*np.sqrt(1+pan)
bed('home/fireplace_1.ogg',0,48,1.1,-.3,1.5,7);bed('outside/wind_howl_1.ogg',0,50,.35,.3,4,2);bed('home/clock_tick_1.ogg',2,49.4,.55,.5,3,.05)
m=L('music/cosy_soul_release.ogg',2)[:int(42*R)].copy();m[:3*R]*=np.linspace(0,1,3*R)[:,None];m[-9*R:]*=np.linspace(1,0,9*R)[:,None];dry[int(1*R):int(1*R)+len(m)]+=m*.42
put('home/kettle_whistle_1.ogg',4,.16,.6,.3,cut=6,fi=2.5,fo=.4,skip=14);put('home/pour_tea_1.ogg',11,.45,.4);put('home/cup_clink_2.ogg',15.6,.35,.3)
put('home/book_page_1.ogg',18,.5,-.2);put('home/cat_purr_1.ogg',19.5,.9,-.4,.05,cut=10,fi=1.5,fo=2);put('home/book_page_1.ogg',25,.42,-.2)
put('steps/steps_stairs_1.ogg',30,.34,.7,.5,cut=8,fo=1);put('home/dog_growl_1.ogg',36.5,.42,-.5,.2,cut=5,fi=.5,fo=1.5)
bed('home/lamp_buzz_1.ogg',42,48.6,.7,.4,1.5,.03);put('home/light_switch_1.ogg',48.4,.6,.4)
put('doors/door_knock_2.ogg',52,.8,.2,.55)
put('doors/door_creak_1.ogg',57.5,.55,.3,.5);bed('outside/blizzard_1.ogg',59.5,82,1.3,.2,1.5,3);bed('horror/drone_dark_2.ogg',58,81,1.5,0,4,.3);put('body/heartbeat_slow_1.ogg',60.5,.75,0,.05,cut=20,fi=2,fo=.2)
put('steps/floor_creak_1.ogg',63.5,.4,.3,.4);put('body/breath_scared_2.ogg',65,.4,-.1,.15,cut=9,fi=1,fo=1.5);put('home/match_strike_1.ogg',74,.5,0,.2)
put('horror/hit_low_1.ogg',78.6,1,0,.3)
F=np.fft.rfft;I=np.fft.irfft;Z=N+n;W=np.stack([I(F(wet[:,c],Z)*F(ir[:,c],Z),Z)[:N] for c in(0,1)],1);o=dry+W;o=np.tanh(o*1.1);o/=abs(o).max()/.85
def out(o,p):subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-af','loudnorm=I=-20:TP=-2:LRA=14','-ar','48000','-b:a','224k',p],input=o.astype('<f4').tobytes(),check=True)
out(o,'/home/claude/snd/Night sounds scene.mp3')
T=['cosy_soul_release','cosy_another_august','sad_esther','sad_snowfall','eerie_haunted_beach','eerie_goodbye_lullaby','dark_lost_place','dark_shadows_gather'];s=[]
for i,x in enumerate(T):
    y=L(f'music/{x}.ogg',2);a=int(len(y)*(.2 if len(y)>60*R else .1));y=y[a:a+14*R].copy();y[:R]*=np.linspace(0,1,R)[:,None];y[-2*R:]*=np.linspace(1,0,2*R)[:,None];s+=[y,np.zeros((R//2,2))];print(f"{int(i*14.5)//60}:{int(i*14.5)%60:02d} {x}")
out(np.concatenate(s),'/home/claude/snd/Music medley.mp3')
