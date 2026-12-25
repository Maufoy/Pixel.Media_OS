import re
from vidro_card import foto,esc
for i,im in {1:foto('ft_caixas',1.06,-32,-60),2:foto('ft_ret',1.25,-135,-190),3:foto('ft_cel',1.5,-222,-740),4:foto('ft_recibo',1.5,-395,-640),5:foto('ft_f1',1.2,-110,-220),6:foto('ft_mao',1.2,-110,-150)}.items(): im.save(f'r{i}.jpg',quality=93)
def r(f,L):
    t=open(f,encoding='utf8').read()
    for a,b in L:
        assert t.count(a)>=1,a;t=t.replace(a,b)
    open(f,'w',encoding='utf8',newline='\n').write(t)
# 1A: texto centralizado no cartão e maior
r('p4a.html',[("const w='color:#fff';","const w='color:#fff',cx=(t,[l,p,g,h],f=74,x='')=>`<div style=\"position:absolute;left:${l}px;top:${p}px;width:${g}px;height:${h}px;padding:0 48px;display:flex;align-items:center;gap:30px;font:500 ${f}px/1.12 Archivo;letter-spacing:-.03em;color:#fff\"><span>${t}</span>${x}</div>`;"),
("x(T2[1],'left:104px;right:90px;top:986px;'+w)","cx(T2[1],[56,926,968,368],76)"),("x(T2[2],'left:96px;width:490px;top:812px;'+w)","cx(T2[2],[56,770,560,524],70)"),("x(T2[3],'left:96px;width:450px;top:812px;'+w)","cx(T2[3],[56,770,520,524],70)"),
("x(T2[4],'left:104px;width:520px;top:934px;'+w)+k('R$ 20','right:92px;top:1008px;'+w,150)","cx(T2[4],[56,880,968,414],66,'<b style=\"flex:none;font:500 172px/1 Archivo;letter-spacing:-.05em\">R$ 20</b>')"),("x(T2[5],'left:104px;right:96px;top:934px;'+w)","cx(T2[5],[56,880,968,414],74)")])
# 1B: fotos próprias, com o assunto acima do bloco
t=open('p4b.html',encoding='utf8').read()
for i in range(1,7): t=t.replace(f"bgi('q{i}.jpg')",f"bgi('r{i}.jpg')")
t=t.replace("e=640;","e=690;")
for a,b in [("bl(AZ,600,440,1,CE)","bl(AZ,590,430,1,CE)"),("k('Vendeu<br>tudo.','left:52px;bottom:352px;color:#fff',150)+k('De qual anúncio<br>veio?','left:52px;bottom:56px;color:#fff',140)","k('Vendeu tudo.','left:52px;bottom:440px;color:#fff',114)+k('De qual<br>anúncio veio?','left:50px;bottom:62px;color:#fff',172)"),
("chat('left:662px;top:510px;width:300px',33)","chat('left:730px;top:200px;width:300px',33)"),("lista('left:650px;top:530px;width:300px',44,3)","lista('left:650px;top:330px;width:300px',44,3)"),("k('E agora?','left:470px;right:0;bottom:400px',146)","k('E agora?','left:424px;bottom:408px',146)"),("k('Divida.','left:470px","k('Divida.','left:424px")]:
    assert t.count(a)==1,a;t=t.replace(a,b)
open('p4b.html','w',encoding='utf8').write(t)
# 3: rosto inteiro numa tela só, corrida no lugar do vazio
r('p4c.html',[("left:56px;top:560px;width:1390px;height:790px","left:56px;top:590px;width:1390px;height:760px"),("left:1500px;top:600px;width:1160px;height:750px','tl')","left:1800px;top:590px;width:1000px;height:760px')"),
("left:3240px;top:0;width:1500px;height:800px')","left:3240px;top:0;width:1000px;height:800px')+foto('ft_f1.jpg','50% 52%','left:4110px;top:0;width:1234px;height:570px')"),("left:4990px;top:600px;width:1490px;height:750px","left:5196px;top:600px;width:1284px;height:750px"),
("top:300px;color:#fff;font-size:74px')+lg('left:56px;bottom:56px'","top:290px;color:#fff;font-size:72px')+lg('left:56px;bottom:56px'"),("left:560px;top:680px;width:470px',46)","left:680px;top:560px;width:350px',42)"),
("lista('left:330px;top:236px;width:330px',46,3)","lista('left:300px;top:250px;width:290px',44,3)"),("'left:48px;top:560px',200)","'left:48px;top:606px',190)"),("top:770px;font-size:62px","top:800px;font-size:64px"),("top:1010px;color:'+AZ,280)","top:1040px;color:'+AZ,280)"),("px10('left:560px;top:80px',74,22","px10('left:690px;top:640px',50,16")])
