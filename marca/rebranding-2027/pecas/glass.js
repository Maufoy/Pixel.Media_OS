// Vidro da Pixel: luz colorida vista através do P (unidades do símbolo, 0..192).
const PO=[[[0,0],[192,0],[192,128],[72,128],[72,192],[0,192]],[[72,40],[72,88],[120,88],[120,40]],[[144,144],[192,144],[192,192],[144,192]]];
const SG=PO.flatMap(p=>p.map((a,i)=>[...a,...p[(i+1)%p.length]]));
const hx=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)/255);
function glass(c,{w,h,s,x=0,y=0,rot=0,cor,luz,bg='#07090e',B=8,A=30,pol,solto,esc=0,alfa=.8,claro=0}){const SEG=pol?pol.flatMap(p=>p.map((a,i)=>[...a,...p[(i+1)%p.length]])):SG;
  c.width=w;c.height=h;const g=c.getContext('2d'),im=g.createImageData(w,h),D=im.data,C=cor.map(k=>hx(k).map(v=>v**2.2)),b0=hx(bg),cs=Math.cos(rot),sn=Math.sin(rot),M=Math.min(w,h);
  const L=luz.map(([lx,ly,rx,ry,a,k,f])=>[lx*w,ly*h,rx*M,ry*M,Math.cos(a),Math.sin(a),C[k],f]);
  const campo=(u,v,o)=>{o[0]=o[1]=o[2]=o[3]=0;for(const[lx,ly,rx,ry,ca,sa,k,f]of L){const dx=u-lx,dy=v-ly,p=(dx*ca+dy*sa)/rx,q=(-dx*sa+dy*ca)/ry,e=f*Math.exp(-(p*p+q*q));o[0]+=k[0]*e;o[1]+=k[1]*e;o[2]+=k[2]*e;o[3]+=e}};
  const cl=(q,n)=>(q[n]/(q[3]+1e-6))**(1/2.2)*(1-Math.exp(-2.3*q[3]))**.85;
  const o=[0,0,0,0],o2=[0,0,0,0];let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const X=(i-w*.5),Y=(j-h*.5),px=(X*cs+Y*sn)/s+96+x,py=(-X*sn+Y*cs)/s+96+y;
    let m=1e9,nx=0,ny=0,inn=false;
    for(const[ax,ay,bx,by]of SEG){const ex=bx-ax,ey=by-ay,t=Math.max(0,Math.min(1,((px-ax)*ex+(py-ay)*ey)/(ex*ex+ey*ey))),qx=px-ax-ex*t,qy=py-ay-ey*t,d=qx*qx+qy*qy;if(d<m){m=d;nx=qx;ny=qy}
      if((ay>py)!=(by>py)&&px<(bx-ax)*(py-ay)/(by-ay)+ax)inn=!inn}
    const d=Math.sqrt(m)||1e-6;nx/=d;ny/=d;let r,gg,b;
    // solto: fundo transparente, para usar sobre qualquer cor (a sombra vem do CSS)
    if(solto){const q=(j*w+i)*4;if(!inn)continue;
      const bv=Math.exp(-d/B),k=A*bv*(1+.55*Math.sin(d*2.6)*Math.exp(-d/5))*s;campo(i+(nx*cs-ny*sn)*k,j+(nx*sn+ny*cs)*k,o);
      // claro: transparente no meio, linhas de reflexo perto da borda, como o vidro escuro
      const lz=(nx*cs-ny*sn)+(nx*sn+ny*cs),fio=Math.exp(-d/(claro?.9:1.3)),z=.62*fio+.26*bv*Math.max(0,.35+.65*lz),n=(rnd()-.5)*.02,lin=claro*Math.max(0,Math.sin(d*2.1))*Math.exp(-d/6),som=esc*bv*Math.max(0,-.75*lz);
      for(let m=0;m<3;m++){const v=(o[m]/(o[3]+1e-6))**(1/2.2);D[q+m]=255*((v+(1-v)*Math.min(1,z+lin))*(1-[1,.82,.5][m]*som)+n)}
      const lu=1-Math.exp(-2.3*o[3]);D[q+3]=255*Math.min(1,claro?Math.max(alfa+(1-alfa)*lu,.9*fio,.8*som,.7*lin):alfa+(1-alfa)*lu);continue}
    if(inn){const bv=Math.exp(-d/B),rip=1+.55*Math.sin(d*2.6)*Math.exp(-d/5),k=A*bv*rip*s,wx=(nx*cs-ny*sn)*k,wy=(nx*sn+ny*cs)*k;
      campo(i+wx,j+wy,o);campo(i+wx*1.22,j+wy*1.22,o2);const e=.95+.2*bv,z=.42*Math.exp(-d/.8)*(1-Math.exp(-3*o[3]));
      r=cl(o,0)*e+z;gg=cl(o,1)*e+z;b=cl(o2,2)*e+z}
    else{campo(i,j,o);const e=.13*Math.exp(-d/9);r=cl(o,0)*e;gg=cl(o,1)*e;b=cl(o,2)*e}
    const n=(rnd()-.5)*.028,q=(j*w+i)*4,tm=v=>Math.min(1,v);
    D[q]=255*(b0[0]+(1-b0[0])*tm(r)+n);D[q+1]=255*(b0[1]+(1-b0[1])*tm(gg)+n);D[q+2]=255*(b0[2]+(1-b0[2])*tm(b)+n);D[q+3]=255}
  g.putImageData(im,0,0);return c}
