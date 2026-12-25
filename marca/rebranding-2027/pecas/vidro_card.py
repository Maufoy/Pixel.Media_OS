# Monta as fotos 1080x1350 e aplica um cartão de vidro azul que dobra a imagem na borda.
import numpy as np
from PIL import Image,ImageFilter
W,H=1080,1350
def foto(f,z=1,dx=0,dy=0):
    im=Image.open(f+'.jpg').convert('RGB');im=im.resize((round(W*z),round(H*z)),Image.LANCZOS);o=Image.new('RGB',(W,H));
    if dy>0: o.paste(im.transpose(Image.FLIP_TOP_BOTTOM),(dx,dy-im.height))   # completa o céu/fundo espelhando
    o.paste(im,(dx,dy));return o
def vidro(im,x,y,w,h,r=46,B=74,cor=(.13,.36,.92),f=.80):
    a=np.asarray(im,np.float32)/255;bl=np.asarray(im.filter(ImageFilter.GaussianBlur(15)),np.float32)/255
    X,Y=np.meshgrid(np.arange(W),np.arange(H));px=X-(x+w/2);py=Y-(y+h/2);qx=np.abs(px)-(w/2-r);qy=np.abs(py)-(h/2-r)
    d=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)
    nx=np.where((qx>0)&(qy>0),qx,np.where(qx>qy,1.,0));ny=np.where((qx>0)&(qy>0),qy,np.where(qx>qy,0,1.));l=np.hypot(nx,ny)+1e-6;nx=nx/l*np.sign(px);ny=ny/l*np.sign(py)
    e=np.clip(1-d/B,0,1)**2.2
    def pega(src,k):
        sx=np.clip(X+nx*e*k,0,W-1).astype(int);sy=np.clip(Y+ny*e*k,0,H-1).astype(int);return src[sy,sx]
    c=np.stack([(.55*pega(bl,-150*q)+.45*pega(bl if 0 else a,-150*q))[...,i]*0+(pega(bl,-150*q)[...,i]*(1-e*.75)+pega(a,-150*q)[...,i]*e*.75) for i,q in enumerate((.92,1,1.08))],-1)
    cor=np.array(cor);t=f*(1-.45*e)[...,None];g=c.mean(-1,keepdims=True)
    c=c*(1-t)+cor*(.50+.40*g)*t                                              # vidro tingido, mais claro na borda
    luz=(-nx*.6-ny*.8);bri=np.exp(-d/2.2)*(.35+.65*np.clip(np.abs(luz),0,1))+.34*np.exp(-((d-13)/6)**2)*np.clip(luz,0,1)+.16*np.exp(-((d-20)/11)**2)*np.clip(-luz,0,1)
    c=c+(1-c)*bri[...,None]
    s=Image.new('L',(W,H),0);s.paste(120,(int(x+14),int(y+34),int(x+w-14),int(y+h+26)));s=np.asarray(s.filter(ImageFilter.GaussianBlur(30)),np.float32)[...,None]/255
    base=a*(1-s*.55);m=np.clip(d+.5,0,1)[...,None];return Image.fromarray((np.clip(base*(1-m)+c*m,0,1)*255).astype('uint8'))
def esc(im,topo,base):  # escurece de leve atrás do título
    a=np.asarray(im,np.float32);y=np.linspace(0,1,H)[:,None,None];k=topo*np.clip(1-y/.42,0,1)+base*np.clip((y-.5)/.5,0,1);return Image.fromarray((a*(1-k)+np.array([10,20,46])*k).astype('uint8'))
if __name__=='__main__':
    F={1:esc(foto('ft_caixas'),0,.9),2:foto('ft_ret',1.08,-43,210),3:foto('ft_cel',1.5,-290,-420),4:foto('ft_recibo',1.5,-395,-440),5:esc(foto('ft_f1',1.12,-60,0),.5,0),6:esc(foto('ft_mao',1.05,-10,150),.4,0)}
    C={2:(56,926,968,368),3:(56,770,560,524),4:(56,770,520,524),5:(56,880,968,414),6:(56,880,968,414)}
    for i,im in F.items():
        im.save(f'q{i}.jpg',quality=93)
        if i in C: vidro(im,*C[i]).save(f'v{i}.jpg',quality=93)
    o=Image.new('RGB',(1500,1250),'white')
    for i in range(1,7): o.paste(Image.open(f'v{i}.jpg' if i in C else f'q{i}.jpg').resize((490,612)),(((i-1)%3)*500,((i-1)//3)*625))
    o.save('chk.png')
