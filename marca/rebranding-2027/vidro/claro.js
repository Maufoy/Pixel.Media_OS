// Vidro claro da Pixel em três estilos, sempre com as formas do P (PO, de glass.js) e do pixel.
const PX=[[[0,0],[48,0],[48,48],[0,48]]],P1=PO.slice(0,2);
const arred=(p,r)=>p.flatMap((b,i)=>{const a=p[(i+p.length-1)%p.length],c=p[(i+1)%p.length],u=(q)=>{const x=q[0]-b[0],y=q[1]-b[1],l=Math.hypot(x,y),k=Math.min(r,l/2.2)/l;return[b[0]+x*k,b[1]+y*k]},s=u(a),e=u(c);return[...Array(9)].map((_,j)=>{const t=j/8,m=1-t;return[m*m*s[0]+2*m*t*b[0]+t*t*e[0],m*m*s[1]+2*m*t*b[1]+t*t*e[1]]})});
const cen=P=>{const X=P.flat().map(v=>v[0]),Y=P.flat().map(v=>v[1]);return[(Math.min(...X)+Math.max(...X))/2,(Math.min(...Y)+Math.max(...Y))/2]};
// 1. placas finas sobrepostas
let _g=0;
function placa(P,{x,y,s,rot=0,r=7,f,luz=.55,b=16}){const[cx,cy]=cen(P),c=Math.cos(rot),n=Math.sin(rot),d=P.map(p=>arred(p,r).map(([a,e])=>{const X=(a-cx)*s,Y=(e-cy)*s;return(x+X*c-Y*n).toFixed(1)+' '+(y+X*n+Y*c).toFixed(1)})).map(q=>'M'+q.join('L')+'Z').join(''),id='pl'+_g++;
 return `<div style="position:absolute;inset:0;clip-path:path(evenodd,'${d}');backdrop-filter:blur(${b}px);background:${f}"></div><svg style="position:absolute;inset:0;width:100%;height:100%;overflow:visible"><defs><linearGradient id=${id} x1=0 y1=0 x2=1 y2=1><stop offset=0 stop-color="#8fb2de"/><stop offset=.28 stop-color="#ffffff"/><stop offset=.5 stop-color="#5fa8ee"/><stop offset=.66 stop-color="#ffffff"/><stop offset=.84 stop-color="#3f7fd8"/><stop offset=1 stop-color="#cfe6ff"/></linearGradient></defs><path d="${d}" fill=none stroke="url(#${id})" stroke-width=4.5 opacity=.85 /><path d="${d}" fill=none stroke="#4f7fc0" stroke-width=.8 opacity=.55 /></svg>`}
// 2. peças com espessura, em perspectiva
function peca(g,P,{x,y,s,rx=0,ry=0,rz=0,e=5,r=9,blur=0,op=1,tom='#6fa8ee'}){const[cx,cy]=cen(P),S=Math.sin,C=Math.cos,pr=(a,b,z)=>{let X=(a-cx)*s,Y=(b-cy)*s,Z=z*s,t;t=X*C(rz)-Y*S(rz);Y=X*S(rz)+Y*C(rz);X=t;t=Y*C(rx)-Z*S(rx);Z=Y*S(rx)+Z*C(rx);Y=t;t=X*C(ry)+Z*S(ry);Z=-X*S(ry)+Z*C(ry);X=t;const k=1500/(1500-Z);return[x+X*k,y+Y*k]};
 g.save();g.globalAlpha=op;g.filter=blur?`blur(${blur}px)`:'none';const R=P.map(p=>arred(p,r)),F=R.map(p=>p.map(([a,b])=>pr(a,b,e))),T=R.map(p=>p.map(([a,b])=>pr(a,b,-e)));
 const cam=L=>{const p=new Path2D;L.forEach(q=>{q.forEach((v,i)=>i?p.lineTo(...v):p.moveTo(...v));p.closePath()});return p},pf=cam(F),pt=cam(T),A=F.flat(),x0=Math.min(...A.map(v=>v[0])),x1=Math.max(...A.map(v=>v[0])),y0=Math.min(...A.map(v=>v[1])),y1=Math.max(...A.map(v=>v[1]));
 g.save();g.shadowColor='#3f74c038';g.shadowBlur=34*s/2;g.shadowOffsetY=20*s/2;g.fillStyle='#ffffff2e';g.fill(pt,'evenodd');g.restore();
 F.forEach((q,m)=>q.forEach((v,i)=>{const j=(i+1)%q.length,a=T[m][i],b=T[m][j],w=q[j],an=Math.atan2(w[1]-v[1],w[0]-v[0]),l=.5+.5*Math.sin(an*2+.9),br=.5+.5*Math.cos(an-2.4);g.fillStyle=`rgba(${120+120*l|0},${165+78*l|0},${232+22*l|0},${.4+.5*br})`;g.beginPath();g.moveTo(...v);g.lineTo(...w);g.lineTo(...b);g.lineTo(...a);g.closePath();g.fill()}));
 let k=g.createLinearGradient(x0,y0,x1,y1);k.addColorStop(0,'#ffffffd0');k.addColorStop(.45,'#f3f8ff9a');k.addColorStop(1,tom+'70');g.fillStyle=k;g.fill(pf,'evenodd');
 g.save();g.clip(pf,'evenodd');g.filter=`blur(${5*s}px)`;g.lineWidth=7*s;g.strokeStyle='#ffffffcc';g.stroke(pf);g.restore();
 k=g.createLinearGradient(x0,y1,x1,y0);k.addColorStop(0,'#5b93e2');k.addColorStop(.4,'#ffffff');k.addColorStop(.7,'#8ab8f4');k.addColorStop(1,'#ffffff');g.strokeStyle=k;g.lineWidth=1.1*Math.max(1,s*.7);g.stroke(pf);g.restore()}
// 3. cristal branco com arco-íris discreto
function cristal(c,{w,h,s,x=0,y=0,rot=0,P=PO,B=9,K=2.6,iris=1}){const SEG=P.map(p=>p.map((a,i)=>[...a,...p[(i+1)%p.length]])).flat();c.width=w;c.height=h;const g=c.getContext('2d'),im=g.createImageData(w,h),D=im.data,cs=Math.cos(rot),sn=Math.sin(rot),G=(u,m,v)=>Math.exp(-(((u-m)/v)**2));
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){const X=i-w/2,Y=j-h/2,px=(X*cs+Y*sn)/s+96+x,py=(-X*sn+Y*cs)/s+96+y;let sm=0,nx=0,ny=0,dm=1e9;
  for(const[ax,ay,bx,by]of SEG){const ex=bx-ax,ey=by-ay,t=Math.max(0,Math.min(1,((px-ax)*ex+(py-ay)*ey)/(ex*ex+ey*ey))),qx=px-ax-ex*t,qy=py-ay-ey*t,d=Math.hypot(qx,qy)+1e-6,k=Math.exp(-d/K);sm+=k;nx+=k*qx/d;ny+=k*qy/d;if(d<dm)dm=d}
  const q=(j*w+i)*4;if(sm<1e-9)continue;const d=.55*dm+.45*Math.max(0,-K*Math.log(sm)),l=Math.hypot(nx,ny)||1;nx/=l;ny/=l;const rx=nx*cs-ny*sn,ry=nx*sn+ny*cs,an=Math.atan2(ry,rx),lz=.5+.5*Math.cos(an-.95),fl=Math.sin(px*.035+py*.021+1.1),
   fio=(.5+.5*Math.sin(d*2.7+fl*2.2+an))*Math.exp(-d/(B*.42)),som=.2*Math.exp(-d/(B*1.25))*(1-lz)+.1*Math.exp(-d/(B*2.4)),bor=.26*Math.exp(-d/.6);
  const u=(d-B*(.95+.18*fl))/(B*.42),fo=iris*Math.max(0,Math.sin(px*.026-py*.031+an+.4))**2*(.2+.6*(1-lz));
  const dk=Math.min(.9,.62*fio*(.35+.65*(1-lz*.7))+som+bor);let r=1-dk*.94,gg=1-dk*.88,b=1-dk*.76;
  r-=fo*(.62*G(u,.75,.55)+.18*G(u,0,.3));gg-=fo*(.34*G(u,-.75,.5)+.42*G(u,.95,.45));b-=fo*(.66*G(u,-.6,.5));
  const br=.75*lz*G(d,B*.5,B*.16);r+=(1-r)*br;gg+=(1-gg)*br;b+=(1-b)*br;D[q]=255*r;D[q+1]=255*gg;D[q+2]=255*b;D[q+3]=255*Math.min(1,.62+dk+.38*Math.exp(-d/(B*2)))}
 g.putImageData(im,0,0);
 // recorta com cantos levemente arredondados e contorno fino
 g.translate(w/2,h/2);g.rotate(rot);g.scale(s,s);g.translate(-96-x,-96-y);const cam=new Path2D;P.forEach(p=>{arred(p,4).forEach((v,i)=>i?cam.lineTo(...v):cam.moveTo(...v));cam.closePath()});
 g.globalCompositeOperation='destination-in';g.fill(cam,'evenodd');g.globalCompositeOperation='source-over';g.lineWidth=.55;g.strokeStyle='#5d6b8099';g.stroke(cam);g.setTransform(1,0,0,1,0,0)}
