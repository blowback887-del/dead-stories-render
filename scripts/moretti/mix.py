from ep import *
import librosa
from scipy.signal import fftconvolve
rng=np.random.default_rng(3);N=int((END+.05)*R)
dry=np.zeros((N,2),np.float32);big=np.zeros((N,2),np.float32);room=np.zeros((N,2),np.float32)
def put(y,at,g=1,pan=0,b=0,r=0,cut=None,fi=.005,fo=.03,skip=0):
    if isinstance(y,str):y=dec(SD+y)
    y=y[int(skip*R):].copy()
    if cut:y=y[:int(cut*R)]
    i=int(at*R);y=y[:max(0,N-i)]
    if len(y)<50:return
    a=min(len(y),max(1,int(fi*R)));y[:a]*=np.linspace(0,1,a);a=min(len(y),max(1,int(fo*R)));y[-a:]*=np.linspace(1,0,a)
    s=np.stack([y*np.sqrt((1-pan)/2),y*np.sqrt((1+pan)/2)],1)*1.41*g
    dry[i:i+len(y)]+=s;big[i:i+len(y)]+=s*b;room[i:i+len(y)]+=s*r
def bed(f,a,b,g,fi=1.5,fo=1.5,pan=0,rate=1):
    y=dec(SD+f);d=int((b-a)*R);x=int(.8*R);o=y
    while len(o)<d:
        w=np.linspace(0,1,x);o=np.concatenate([o[:-x],o[-x:]*(1-w)+y[:x]*w,y[x:]])
    put(o[:d],a,g,pan,fi=fi,fo=fo)
act=lambda y:np.sqrt(np.percentile(np.convolve(y**2,np.ones(2400)/2400,'same'),80))
G={k:.15/act(v) for k,v in V.items()};G['m']*=1.05;G['L']=G['l']*1.15
low=lambda y:y+.35*librosa.effects.preemphasis(y,coef=-.93)*.12
for i,e in enumerate(E):
    k=e[0]
    if k=='-':continue
    y=V['l' if k=='L' else k][int(e[1]*R):int(e[2]*R)]
    death=k!='m';put(low(y) if death else y,T[i],G[k],0 if death else .08,b=.16 if death else 0,r=0 if death else .14,fi=.01,fo=.04)
    # паузы: концовка
A=ix;t_=lambda s,o=0:T[A(s)]+o;en=lambda s,o=0:T[A(s)]+E[A(s)][2]-E[A(s)][1]+o
# места
put('horror/hit_low_1.ogg',.15,.55);put('horror/whoosh_low_1.ogg',.0,.3)
bed('outside/night_crickets_1.ogg',1.4,t_('Своих'),.32,.4,.6)
bed('outside/wind_howl_1.ogg',t_('Я пришёл',-.3),t_('Он налил')+.3,.5,1,1);bed('horror/drone_dark_2.ogg',t_('Я пришёл',-.4),t_('Стоп')+.1,1.0,1.5,.15)
for j,c in enumerate(np.arange(t_('Я пришёл',.1),t_('Я позвонил')-.5,1.25)):put('steps/steps_stairs_1.ogg' if j%2 else 'steps/steps_wood_1.ogg',c,.3,(-1)**j*.12,b=.5,cut=.9,fo=.3,skip=.0 if j%2==0 else .9)
put('doors/doorbell_old_1.ogg',en('Я позвонил',.12),.5,.1,r=.35,cut=1.6,fo=.4)
put('doors/door_creak_1.ogg',t_('Он открыл',-.45),.28,.2,r=.3,cut=1.6,fo=.5)
put('horror/hit_soft_1.ogg',t_('Увидел')+1.62,.35);put('home/cloth_rustle_1.ogg',t_('Увидел')+1.6,.35,cut=.5)
put('doors/door_close_1.ogg',en('Я вошёл',.25),.4,.1,b=.2,r=.2)
k0,k1=t_('Он налил'),t_('До двери')
bed('home/fridge_hum_2.ogg',k0,k1+2,.45);bed('home/clock_tick_1.ogg',k0+.5,k1,.5,2,1,.35)
put('home/pour_tea_1.ogg',k0+.2,.32,-.25,r=.2,cut=2.4,fo=.5)
put('home/cup_clink_2.ogg',t_('Свой')+1.15,.28,.2,r=.2);put('home/cup_clink_1.ogg',en('Свой',.05),.3,.2,r=.2)
put('home/chair_creak_1.ogg',en('Тридцать',.1),.25,.3,cut=1.2,fo=.3)
for s in('Я молчал','Я смотрел'):put('horror/hit_soft_1.ogg',t_(s,-.05),.3)
put('home/chair_creak_2.ogg',t_('Пятнадцать',-.15),.4,.3,cut=1,fo=.3);put('horror/hit_low_1.ogg',t_('Пятнадцать')+.05,.25,cut=1.2,fo=.6)
bed('home/clock_tick_2.ogg',t_('На стене',-.1),t_('Десять')+.3,1.5,.2,.4,.2)
bed('body/heartbeat_slow_1.ogg',t_('На стене'),en('Ты уверен',.4),.45,1,.3)
put('horror/hit_low_2.ogg',t_('Ты уверен',-.05),.45)
put('home/drawer_1.ogg',t_('Он достал'),.35,-.3,r=.2,cut=1.3,fo=.3);put('home/paper_rustle_1.ogg',t_('Он достал')+1.2,.3,-.1,cut=1.6,fo=.4)
put('home/pen_write_1.ogg',t_('Он написал'),.5,.1,cut=2.6,fo=.3);put('home/pen_write_2.ogg',t_('Я тоже'),.5,-.1,cut=2.2,fo=.3)
put('horror/hit_soft_1.ogg',en('Я тоже',.05),.5)
bed('outside/wind_howl_1.ogg',t_('До двери'),en('Я вышел',.4),.5,1.5,.03);bed('horror/drone_dark_1.ogg',t_('До двери')+1,en('Я вышел',.4),.8,2,.03)
put('doors/door_creak_2.ogg',t_('До двери')+1.8,.25,.2,r=.3,cut=1.6,fo=.5)
for j in range(3):put('steps/steps_wood_1.ogg',t_('Я вышел')+.2+j*.85,.3,b=.5,cut=.8,fo=.3)
# поворот: полная тишина, фраза, удар
h=en('Я искал',.12);put('horror/hit_low_2.ogg',h,1.0,b=.3);put('horror/hit_low_1.ogg',h,.5);put('horror/strings_creepy_1.ogg',h+.1,.18,cut=2.4,fi=.3,fo=1)
bed('outside/wind_howl_2.ogg',h+.6,t_('Он сам')+1,.42,1.5,2);bed('horror/drone_cold_1.ogg',h+1.2,en('Ни ты, ни я.',0) if 0 else T[A('Он сам')],.75,2,.2)
put('horror/piano_low_1.ogg',t_('Там жил'),.22,b=.4,cut=5,fo=2)
bed('body/heartbeat_slow_1.ogg',t_('Моретти ещё'),t_('Я открыл'),.55,.5,.4)
put('home/book_page_1.ogg',t_('Я открыл')+.3,.5,-.1,b=.2,cut=1.8,fo=.4);put('horror/hit_low_1.ogg',t_('Винсент Моретти.|В')+0,.4)
put('horror/gong_low_1.ogg',en('Винсент Моретти.|В',-.05),.25,b=.3,cut=4,fo=2)
bed('body/heartbeat_fast_1.ogg',t_('Считал'),t_('Я показал'),.6,.4,.3)
put('home/paper_rustle_2.ogg',t_('Я показал')+.2,.4,cut=1.5,fo=.4)
n=max(i for i,e in enumerate(E) if e[4]=='Ни ты, ни я.');put('horror/hit_low_2.ogg',T[n]+E[n][2]-E[n][1]+.05,.6)
bed('horror/drone_dark_2.ogg',T[n+1],END-.6,1.2,1.5,.4);put('horror/riser_slow_1.ogg',END-2.2-8.1,.35,fo=.05)
put('horror/hit_low_1.ogg',END-2.15,.95,b=.4);put('horror/hit_low_2.ogg',END-2.15,.8,b=.3)
def ir(d,k,s,sm):
    n=int(d*R);z=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/R*k)[:,None];z=np.stack([np.convolve(z[:,c],np.ones(sm)/sm,'same') for c in(0,1)],1);return (z/np.sqrt((z**2).sum(0))).astype(np.float32)
for w,z in((big,ir(2.6,2.4,1,10)),(room,ir(.7,8,2,5))):
    for c in(0,1):dry[:,c]+=fftconvolve(w[:,c],z[:,c])[:N]
o=np.tanh(dry*1.6);o*=.9/abs(o).max();o.astype('<f4').tofile('mix.f32')
subprocess.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i mix.f32 -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True,check=True);print('mix',END)
