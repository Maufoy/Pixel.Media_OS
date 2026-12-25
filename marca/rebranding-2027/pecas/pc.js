const AZ='#1f5fe0',GE='#dbe9fb',CL='#f6faff',NO='#121c33',GR='#101214',CO='#ff5a3c',CE='#c9e0ff';
const T=bg=>bg==AZ?['#fff',CE]:bg==NO?['#fff',CO]:[GR,CO];
const cab=(t,d)=>`<div class=h><b>${t}</b><span>${d}</span></div>`;
const foto=(f,pos,st,k='br')=>`<div style="position:absolute;${st};background:url(${f}) ${pos}/cover;clip-path:polygon(${CC[k]})"></div>`;
// post de feed 4:5, medidas em 368x460
const po=(w,bg,t,f,m,pos='50% 45%')=>{const[c,p]=T(bg),k=w/368;return `<div style="flex:none;width:${w}px;height:${w*1.25}px"><div style="position:relative;width:368px;height:460px;zoom:${k};background:${bg};color:${c};overflow:hidden"><div style="position:absolute;left:28px;top:28px">${L(36,c,p)}</div><div style="position:absolute;left:28px;right:20px;top:84px;font:500 38px/1.03 Archivo;letter-spacing:-.035em">${t}</div>${foto(f,pos,'left:28px;right:28px;bottom:28px;height:222px')}<div style="position:absolute;left:232px;right:22px;bottom:28px;height:84px;font:500 15px/1.25 Archivo;display:flex;flex-direction:column;justify-content:space-between"><span>${m}</span><b style="font-weight:700">Pixel Media</b></div></div></div>`};
// página de carrossel só com texto
const pg=(w,bg,n,t,x='')=>{const[c,p]=T(bg),k=w/368;return `<div style="flex:none;width:${w}px;height:${w*1.25}px"><div style="position:relative;width:368px;height:460px;zoom:${k};background:${bg};color:${c};overflow:hidden"><div style="position:absolute;left:28px;top:28px">${L(36,c,p)}</div><div style="position:absolute;right:28px;top:34px;font:500 17px Archivo;opacity:.75">${n}</div>${x}<div style="position:absolute;left:28px;right:24px;bottom:28px;font:500 41px/1.03 Archivo;letter-spacing:-.035em">${t}</div></div></div>`};
// story 9:16, medidas em 291x517
const sy=(bg,x,c=GR,px=CO)=>`<div style="position:relative;flex:none;width:291px;height:517px;background:${bg};background-size:cover;background-position:center;color:${c};overflow:hidden"><div style="position:absolute;left:22px;top:44px">${LK(22,c,px)}</div>${x}</div>`;
const tt=(t,st,s=35)=>`<div style="position:absolute;left:22px;right:18px;${st};font:500 ${s}px/1.03 Archivo;letter-spacing:-.035em">${t}</div>`;
