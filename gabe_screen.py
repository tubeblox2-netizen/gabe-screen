import tkinter, threading, time, os
from tkinter import filedialog, messagebox, ttk
import numpy, cv2, mss, sounddevice, soundfile
from nucleo import ORIG
ICON=b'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'
SMALL=b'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'
import marshal, binascii
NS={'__name__':'orig'}
exec(marshal.loads(ORIG),NS)
tk,np,cv2,os,fd,Base=(NS[k] for k in ('tk','np','cv2','os','filedialog','App'))
OPT={'dir':None,'hd':False}
class FD:
    def __getattr__(s,n): return getattr(fd,n)
    def asksaveasfilename(s,**k):
        if OPT['dir']: k['initialdir']=OPT['dir']
        return fd.asksaveasfilename(**k)
class HDWriter:
    def __init__(s,path,cc,fps,size):
        w,h=size
        s.size=(int(round(w*1080/h/2))*2,1080) if OPT['hd'] else size
        s.w=cv2.VideoWriter(path,cc,fps,s.size)
    def write(s,f):
        if (f.shape[1],f.shape[0])!=s.size: f=cv2.resize(f,s.size,interpolation=cv2.INTER_LANCZOS4)
        s.w.write(f)
    def release(s): s.w.release()
class CV:
    VideoWriter=HDWriter
    def __getattr__(s,n): return getattr(cv2,n)
NS['filedialog']=FD(); NS['cv2']=CV()
T={'light':dict(bg='#f5f7f9',bar='#e9eef3',line='#cfd6de',text='#1b2333',sub='#5a6577',title='#1b2333',dot='#4b5563',pill='#eef1f5',wave='#aab3c0',fill='#ffffff'),
   'dark':dict(bg='#17202f',bar='#1a2835',line='#34455a',text='#eafcff',sub='#aab8c8',title='#e6fdff',dot='#5ee7f5',pill='#232f42',wave='#57758a',fill='#1d2937')}
COL={'play':'#2fae5b','pause':'#f59a23','stop':'#e53935','mic':'#2f7fe0','area':'#ec6a62'}
NAMES={'play':'GRAVAR','pause':'PAUSAR','stop':'PARAR','mic':'MICROFONE','area':'SELECIONAR\nÁREA'}
FONT='Segoe UI'
def rgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
def photo(bgr):
    return tk.PhotoImage(data=binascii.b2a_base64(cv2.imencode('.png',bgr)[1].tobytes(),newline=False))
def disc(size,color,bg,fill,icon,active):
    n=size*3; c=n/2; r=n*.34
    y,x=np.mgrid[0:n,0:n]; d=np.hypot(x-c+.5,y-c+.5)
    col=rgb(color); base=rgb(bg)
    glow=np.clip(1-(d-r)/(n*.16),0,1)**2*(.75 if active else .38)
    img=base+(col-base)*glow[...,None]
    img[d<=r]=rgb(fill)+(col-rgb(fill))*(.55 if active else .14)
    img[(d<=r)&(d>r-n*.025)]=col
    img[(d<=r*.78)&(d>r*.78-n*.008)]=rgb(fill)+(col-rgb(fill))*.45
    img=np.ascontiguousarray(img[...,::-1].astype(np.uint8))
    k=(255,255,255) if active else tuple(int(v) for v in col[::-1])
    P=lambda a,b:(int(c+a*r),int(c+b*r)); w=max(2,int(r*.09))
    box=lambda a,b,e,f:cv2.rectangle(img,P(a,b),P(e,f),k,-1,cv2.LINE_AA)
    line=lambda a,b,e,f:cv2.line(img,P(a,b),P(e,f),k,w,cv2.LINE_AA)
    if icon=='play': cv2.fillPoly(img,[np.array([P(-.22,-.36),P(.4,0),P(-.22,.36)])],k,cv2.LINE_AA)
    elif icon=='pause': box(-.3,-.34,-.08,.34); box(.08,-.34,.3,.34)
    elif icon=='stop': box(-.3,-.3,.3,.3)
    elif icon=='mic':
        box(-.13,-.3,.13,.03)
        for b in (-.3,.03): cv2.circle(img,P(0,b),int(.13*r),k,-1,cv2.LINE_AA)
        cv2.ellipse(img,P(0,.03),(int(.27*r),int(.27*r)),0,0,180,k,w,cv2.LINE_AA)
        line(0,.3,0,.44); line(-.16,.44,.16,.44)
    else:
        for a in (-.4,-.14,.12):
            line(a,-.32,a+.13,-.32); line(a,.24,a+.1,.24)
        for b in (-.32,-.06): line(-.4,b,-.4,b+.14); line(.3,b,.3,b+.12)
        line(.16,.26,.5,.26); line(.33,.09,.33,.43)
    return photo(cv2.resize(img,(size,size),interpolation=cv2.INTER_AREA))
class App(Base):
    def __init__(s,root):
        s.root=root; root.title('GABE SCREEN'); root.geometry('760x420'); root.minsize(680,380)
        s.region=None; s.mic_on=s.recording=s.paused=False; s.frames_thread=None
        s.audio_frames=[]; s.start_time=0; s.elapsed=0; s.mic_device=None
        s.quality='Alta (30 fps)'; s.theme='dark'; s.scale=1.0; s.w,s.h=760,420
        s.extras=True; s.status='Aperte em SELECIONAR ÁREA para começar'; s.clock='00:00'
        s.colors_now={}; s.cache={}; s.levels=[0]*36; s.buttons={}
        s.ico=tk.PhotoImage(data=ICON); root.iconphoto(True,s.ico)
        s.small=tk.PhotoImage(data=SMALL)
        s.canvas=tk.Canvas(root,highlightthickness=0); s.canvas.pack(fill='both',expand=True)
        s.canvas.bind('<Configure>',s.on_resize)
        s.redraw_all(); s.tick(); s.animate()
    def on_resize(s,e):
        s.w,s.h=max(e.width,680),max(e.height,380); s.scale=min(s.w/760,s.h/420); s.redraw_all()
    def text(s,x,y,t,size,fill,bold=False,**k):
        return s.canvas.create_text(x,y,text=t,fill=fill,font=(FONT,-int(size),'bold' if bold else 'normal'),**k)
    def click(s,tag,cmd):
        c=s.canvas
        c.tag_bind(tag,'<Button-1>',lambda e:cmd())
        c.tag_bind(tag,'<Enter>',lambda e:c.config(cursor='hand2'))
        c.tag_bind(tag,'<Leave>',lambda e:c.config(cursor=''))
    def redraw_all(s):
        c,p,w,h,k=s.canvas,T[s.theme],s.w,s.h,s.scale
        if s.timer_exists(): s.clock=c.itemcget(s.timer_id,'text')
        c.delete('all'); c.config(bg=p['bg'])
        c.create_rectangle(0,0,w,64,fill=p['bar'],outline='')
        for y in (32,64): c.create_line(0,y,w,y,fill=p['line'])
        c.create_image(18,16,image=s.small)
        s.text(36,16,'GABE SCREEN',13,p['text'],True,anchor='w')
        if s.extras: s.text(134,16,'v2.0 • PRO',11,p['sub'],anchor='w')
        s.text(16,48,'☀ Tema claro' if s.theme=='dark' else '☾ Tema escuro',12,p['text'],anchor='w',tags='theme')
        s.text(w-40,48,'Configurações',12,p['text'],anchor='e',tags='cfg')
        s.text(w-22,48,'⚙',18,p['text'],tags='cfg')
        s.click('theme',s.toggle_theme); s.click('cfg',s.open_menu)
        y=64+(h-92-328*k)/2
        s.text(w/2,y+30*k,'GABE SCREEN',30*k,p['title'],True)
        s.timer_id=s.text(w/2-8*k,y+75*k,s.clock,38*k,p['text'],True)
        c.create_oval(w/2+64*k,y+70*k,w/2+75*k,y+81*k,fill=p['dot'],outline='')
        for i,n in enumerate(COL):
            cx,cy=w/2+(i-2)*100*k,y+148*k
            s.buttons[n]=dict(cx=cx,cy=cy)
            s.draw_disc(n,s.colors_now.get(n,COL[n]))
            s.text(cx,cy+52*k,NAMES[n],11*k,p['text'],True,justify='center',tags='btn_'+n)
            s.click('btn_'+n,{'play':s.play,'pause':s.pause,'stop':s.stop,'mic':s.toggle_mic,'area':s.select_area}[n])
        s.wy=y+246*k
        s.status_id=s.text(w/2,y+292*k,s.status if s.extras else '',11*k,p['sub'])
        if s.extras:
            s.draw_wave()
            c.create_line(0,h-28,w,h-28,fill=p['line'])
            s.text(w/2,h-14,'Criado por Eliseu Gabriel Antunes da Silva',11,p['sub'])
    def timer_exists(s):
        return bool(getattr(s,'timer_id',None) and s.canvas.type(s.timer_id))
    def draw_disc(s,n,col):
        active=col!=COL[n] and n in s.colors_now
        key=(n,s.theme,int(92*s.scale),active)
        if key not in s.cache:
            p=T[s.theme]; s.cache[key]=disc(key[2],COL[n],p['bg'],p['fill'],n,active)
        b=s.buttons[n]; s.canvas.delete('img_'+n)
        s.canvas.create_image(b['cx'],b['cy'],image=s.cache[key],tags=('btn_'+n,'img_'+n))
    def set_btn_color(s,n,color):
        on={'play':color=='#dc2626','mic':s.mic_on,'area':bool(s.region)}.get(n,False)
        s.colors_now.pop(n,None)
        if on: s.colors_now[n]='on'
        s.draw_disc(n,s.colors_now.get(n,COL[n]))
    def set_status(s,t):
        s.status=t.replace('botao roxo','SELECIONAR ÁREA')
        s.canvas.itemconfig(s.status_id,text=s.status if s.extras else '')
    def draw_wave(s):
        c,p,k,x,y=s.canvas,T[s.theme],s.scale,s.w/2,s.wy
        c.delete('wave')
        a,b,r=x-110*k,x+110*k,19*k
        c.create_line(a,y,b,y,width=2*r+2,capstyle='round',fill=p['line'],tags='wave')
        c.create_line(a,y,b,y,width=2*r,capstyle='round',fill=p['pill'],tags='wave')
        for i,v in enumerate(s.levels):
            bx=a+i*(b-a)/35; bh=(2+[1,4,2,7,3,9,5,2][i%8]*.4+v*13)*k
            c.create_line(bx,y-bh,bx,y+bh,width=max(2,2*k),fill=p['wave'],tags='wave')
    def animate(s):
        if s.extras:
            v=0
            if s.recording and not s.paused and s.audio_frames:
                v=min(1,float(np.abs(s.audio_frames[-1]).mean())*12)
            s.levels=s.levels[1:]+[v]; s.draw_wave()
        s.root.after(80,s.animate)
    def toggle_theme(s):
        s.theme='light' if s.theme=='dark' else 'dark'; s.redraw_all()
    def open_menu(s):
        p=T[s.theme]
        m=tk.Menu(s.root,tearoff=0,bg=p['fill'],fg=p['text'],activebackground=p['line'],activeforeground=p['text'],font=(FONT,10))
        m.add_command(label='Ocultar Informações Extras' if s.extras else 'Mostrar Informações Extras',command=s.toggle_extras)
        m.add_command(label='Diretório de Gravação…',command=s.pick_dir)
        m.add_command(label=('✓ ' if OPT['hd'] else '')+'Qualidade 1080p',command=s.toggle_hd)
        m.add_command(label=('✓ ' if '60' in s.quality else '')+'60 FPS',command=s.toggle_fps)
        m.add_separator(); m.add_command(label='Microfone e mais opções…',command=s.open_settings)
        m.tk_popup(s.root.winfo_rootx()+s.w-230,s.root.winfo_rooty()+62)
    def toggle_extras(s):
        s.extras=not s.extras; s.redraw_all()
    def pick_dir(s):
        d=fd.askdirectory(title='Diretório de Gravação')
        if d: OPT['dir']=d; s.set_status('Gravações em: '+d)
    def busy(s):
        if s.recording: s.set_status('Pare a gravação antes de mudar a qualidade')
        return s.recording
    def toggle_hd(s):
        if not s.busy(): OPT['hd']=not OPT['hd']; s.set_status('1080p ligado' if OPT['hd'] else 'Resolução original')
    def toggle_fps(s):
        if not s.busy():
            s.quality='Alta (30 fps)' if '60' in s.quality else 'Maxima (60 fps)'; s.set_status('Qualidade: '+s.quality)
def open_settings(s):
    p=T[s.theme]; win=tk.Toplevel(s.root); win.title('Configurações - GABE SCREEN')
    win.configure(bg=p['bg']); win.resizable(False,False); win.transient(s.root)
    win.geometry('+%d+%d'%(s.root.winfo_rootx()+170,s.root.winfo_rooty()+40))
    def label(t,size=10,bold=False,color='text',**k):
        tk.Label(win,text=t,bg=p['bg'],fg=p[color],font=(FONT,size,'bold' if bold else 'normal')).pack(**k)
    def select(var,values):
        o=tk.OptionMenu(win,var,*values)
        o.config(bg=p['fill'],fg=p['text'],activebackground=p['pill'],activeforeground=p['text'],relief='flat',bd=0,
                 highlightthickness=1,highlightbackground=p['line'],font=(FONT,10),width=40,anchor='w',cursor='hand2')
        o['menu'].config(bg=p['fill'],fg=p['text'],activebackground=p['line'],activeforeground=p['text'],font=(FONT,10))
        o.pack(padx=24,pady=(4,14),ipady=3)
    names,ids=['Padrão do Windows'],[None]
    if NS['HAS_AUDIO']:
        try:
            for i,d in enumerate(NS['sd'].query_devices()):
                if d.get('max_input_channels',0)>0: names.append(f"{i}: {d['name']}"); ids.append(i)
        except Exception: pass
    mic=tk.StringVar(win,names[ids.index(s.mic_device)] if s.mic_device in ids else names[0])
    q=tk.StringVar(win,s.quality)
    label('Configurações',16,True,'title',pady=(16,14))
    label('Microfone',10,True,anchor='w',padx=24); select(mic,names)
    label('Qualidade do vídeo',10,True,anchor='w',padx=24)
    select(q,['Baixa (15 fps)','Media (24 fps)','Alta (30 fps)','Maxima (60 fps)'])
    def save():
        s.mic_device=ids[names.index(mic.get())]; s.quality=q.get()
        s.set_status('Configurações salvas: '+s.quality); win.destroy()
    tk.Button(win,text='Salvar',command=save,bg=COL['play'],fg='white',activebackground='#27954d',activeforeground='white',
              relief='flat',bd=0,font=(FONT,11,'bold'),width=16,cursor='hand2').pack(pady=(4,20),ipady=4)
App.open_settings=open_settings
T['dark'].update(bg='#192330',bar='#242f3d',line='#3a4759',title='#a5f6fb',text='#e6fdff',dot='#4ef08f',pill='#222e3e',fill='#1c2735')
CFG=os.path.join(os.environ.get('APPDATA') or os.path.expanduser('~'),'gabe_screen_tema.txt')
def load():
    try:
        with open(CFG) as f: t=f.read().strip()
        return t if t in T else 'dark'
    except OSError: return 'dark'
def save_theme(t):
    try:
        with open(CFG,'w') as f: f.write(t)
    except OSError: pass
def titlebar(s):
    try:
        import ctypes
        s.root.update_idletasks()
        h=ctypes.windll.user32.GetParent(s.root.winfo_id()); v=ctypes.c_int(int(s.theme=='dark'))
        ctypes.windll.dwmapi.DwmSetWindowAttribute(h,20,ctypes.byref(v),4)
    except Exception: pass
init0=App.__init__
def init(s,root):
    init0(s,root)
    s.theme=load(); s.status='Pronto para gravar'
    root.geometry('900x270'); root.minsize(800,240)
    s.w,s.h=900,270
    for key,fn in (('<F9>',s.play),('<F10>',s.pause),('<F11>',s.stop)): root.bind(key,lambda e,f=fn:f())
    s.redraw_all(); titlebar(s)
def on_resize(s,e):
    s.w,s.h=max(e.width,800),max(e.height,240); s.redraw_all()
def redraw(s):
    c,p,w,h=s.canvas,T[s.theme],s.w,s.h
    k=s.scale=min(w/900,h/270); o=(h-270*k)/2
    if s.timer_exists(): s.clock=c.itemcget(s.timer_id,'text')
    c.delete('all'); c.config(bg=p['bg'])
    c.create_rectangle(0,0,w,h,fill=p['bg'],outline='',tags='back')
    c.tag_bind('back','<Button-1>',lambda e:c.delete('menu'))
    c.create_rectangle(0,0,w,30,fill=p['bar'],outline=''); c.create_line(0,30,w,30,fill=p['line'])
    c.create_image(18,15,image=s.small)
    s.text(36,15,'GABE SCREEN',13,p['text'],True,anchor='w')
    if s.extras: s.text(134,15,'v2.0 • PRO',11,p['sub'],anchor='w')
    s.text(w-145,15,'☀ Tema claro' if s.theme=='dark' else '☾ Tema escuro',12,p['text'],anchor='e',tags='theme')
    s.text(w-38,15,'Configurações',12,p['text'],anchor='e',tags='cfg')
    s.text(w-20,15,'⚙',17,p['text'],tags='cfg')
    s.click('theme',s.toggle_theme); s.click('cfg',s.open_menu)
    if s.theme=='dark':
        for dx,dy in ((-2,0),(2,0),(0,-2),(0,2)): s.text(w/2+dx,o+52*k+dy,'GABE SCREEN',28*k,'#1f6f7c',True)
    s.text(w/2,o+52*k,'GABE SCREEN',28*k,p['title'],True)
    s.timer_id=s.text(w/2-8*k,o+88*k,s.clock,32*k,p['text'],True)
    c.create_oval(w/2+54*k,o+83*k,w/2+64*k,o+93*k,fill=p['dot'],outline='')
    cmds={'play':s.play,'pause':s.pause,'stop':s.stop,'mic':s.toggle_mic,'area':s.select_area}
    for i,n in enumerate(COL):
        cx,cy=w/2+(i-2)*112*k,o+140*k
        s.buttons[n]=dict(cx=cx,cy=cy); s.draw_disc(n,s.colors_now.get(n,COL[n]))
        s.text(cx,cy+39*k,NAMES[n].replace('\n',' '),11*k,p['text'],True,tags='btn_'+n)
        s.click('btn_'+n,cmds[n])
    s.wy=o+210*k
    if s.extras:
        s.draw_wave()
        c.create_rectangle(0,h-26,w,h,fill=p['bar'],outline=''); c.create_line(0,h-26,w,h-26,fill=p['line'])
        c.create_oval(12,h-17,20,h-9,fill='#35d07a',outline='')
        s.text(w-12,h-13,'Criado por Eliseu Gabriel Antunes da Silva',11,p['sub'],anchor='e')
    s.status_id=s.text(26,h-13,s.status if s.extras else '',11,p['sub'],anchor='w')
def disc_(s,n,col):
    active=col!=COL[n] and n in s.colors_now
    key=(n,s.theme,int(86*s.scale),active)
    if key not in s.cache:
        p=T[s.theme]; s.cache[key]=disc(key[2],COL[n],p['bg'],p['fill'],n,active)
    b=s.buttons[n]; s.canvas.delete('img_'+n)
    s.canvas.create_image(b['cx'],b['cy'],image=s.cache[key],tags=('btn_'+n,'img_'+n))
    s.canvas.tag_raise('img_'+n,'back')
    s.canvas.tag_raise('menu')
def wave(s):
    c,p,k,x,y=s.canvas,T[s.theme],s.scale,s.w/2,s.wy
    c.delete('wave')
    a,b,r=x-105*k,x+105*k,14*k
    for width,col in ((2*r+2,p['line']),(2*r,p['pill'])):
        c.create_line(a,y,b,y,width=width,capstyle='round',fill=col,tags='wave')
    for i,v in enumerate(s.levels):
        bx=a+i*(b-a)/35; bh=(2+[1,4,2,7,3,9,5,2][i%8]*.6+v*8)*k
        col=('#4a86b8','#5ee7f5','#4ef08f','#5d7a80','#d9596a')[min(4,i*5//36)]
        c.create_line(bx,y-bh,bx,y+bh,width=max(2,2*k),fill=col,tags='wave')
    c.tag_raise('menu')
def status(s,t):
    t=t.replace('botao roxo','SELECIONAR ÁREA').replace(' (a janela do gravador nao entra no video)','')
    s.status=t.replace('\n',' ')[:80]
    s.canvas.itemconfig(s.status_id,text=s.status if s.extras else '')
def toggle_theme(s):
    s.theme='light' if s.theme=='dark' else 'dark'; save_theme(s.theme); s.redraw_all(); titlebar(s)
def menu(s):
    c,p,x=s.canvas,T[s.theme],s.w-240
    if c.find_withtag('menu'): c.delete('menu'); return
    c.create_rectangle(x,34,x+232,212,fill=p['pill'],outline=p['line'],tags='menu')
    s.text(x+14,50,'⚙  CONFIGURAÇÕES',12,p['text'],True,anchor='w',tags='menu')
    c.create_line(x+12,64,x+220,64,fill=p['line'],tags='menu')
    rows=(('Ocultar Painel / Informações',s.toggle_extras),('Diretório de Gravação',s.pick_dir),
          (('✓ ' if OPT['hd'] else '')+'Qualidade 1080p',s.toggle_hd),(('✓ ' if '60' in s.quality else '')+'60 FPS',s.toggle_fps),
          ('Microfone e vídeo',s.open_settings),('Atalhos',lambda:s.set_status('F9 gravar • F10 pausar • F11 parar')))
    for i,(label,fn) in enumerate(rows):
        tag='m%d'%i; y=80+i*23
        c.create_rectangle(x+4,y-11,x+228,y+11,fill=p['pill'],outline='',tags=('menu',tag))
        s.text(x+14,y,label,12,p['text'],anchor='w',tags=('menu',tag))
        s.click(tag,lambda f=fn:(c.delete('menu'),f()))
    on=not s.extras
    c.create_line(x+192,80,x+210,80,width=14,capstyle='round',fill='#3b93e8' if on else p['line'],tags=('menu','m0'))
    kx=x+(210 if on else 192); c.create_oval(kx-5,75,kx+5,85,fill='white',outline='',tags=('menu','m0'))
App.__init__,App.on_resize,App.redraw_all,App.draw_disc,App.draw_wave,App.set_status,App.toggle_theme,App.open_menu=init,on_resize,redraw,disc_,wave,status,toggle_theme,menu
root=tk.Tk(); App(root); root.mainloop()
