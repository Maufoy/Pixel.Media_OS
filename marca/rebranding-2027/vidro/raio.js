// Vidro simulado: traça a luz por dentro das peças (refração, reflexo na borda, desfoque e cor pela espessura).
// raio(canvas,{pecas:[{x,y,z,w,h,r,t,rx,ry,rz,p,rug,tom,g}],fundo:[[c0,c1],ang,meio],manchas,foco,abre,n})  altura da imagem = 2 unidades
const VS='#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}';
const FS=N=>`#version 300 es
precision highp float;precision highp int;out vec4 O;uniform vec2 R;uniform int S;uniform float foco,abre,ior,orto;uniform vec3 C[${N}];uniform mat3 M[${N}];uniform vec4 D[${N}];uniform vec4 G[${N}];uniform vec4 T[${N}];uniform vec3 f0,f1,f2;uniform vec4 fg;uniform vec4 B[4];uniform vec3 BC[4];
uint s;float rnd(){s=s*747796405u+2891336453u;uint w=((s>>((s>>28u)+4u))^s)*277803737u;w=(w>>22u)^w;return float(w)/4294967296.;}
float bx(vec2 p,vec2 b){vec2 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,q.y),0.);}
float um(int i,vec3 p){vec3 q=(p-C[i])*M[i];vec4 d=D[i];float a;
 if(T[i].w>.5){vec2 u=q.xy/d.x;float o=min(bx(u-vec2(0.,.333),vec2(1.,.667)-d.z/d.x),bx(u-vec2(-.625,0.),vec2(.375,1.)-d.z/d.x))-d.z/d.x;a=max(o,-(bx(u-vec2(0.,.333),vec2(.25)-d.z/d.x*.6)-d.z/d.x*.6))*d.x;}
 else a=bx(q.xy,d.xy-d.z)-d.z;
 float e=d.w*.75;vec2 w=vec2(a,abs(q.z)-d.w)+e;return min(max(w.x,w.y),0.)+length(max(w,0.))-e;}
float mp(vec3 p,out int k){float m=1e9;k=0;for(int i=0;i<${N};i++){float d=um(i,p);if(d<m){m=d;k=i;}}return m;}
vec3 fundo(vec2 p){float t=clamp(dot(p,fg.xy)*.5+.5+fg.z,0.,1.);vec3 c=t<fg.w?mix(f0,f1,smoothstep(0.,1.,t/fg.w)):mix(f1,f2,smoothstep(0.,1.,(t-fg.w)/(1.-fg.w)));for(int i=0;i<4;i++){vec2 q=p-B[i].xy;c=mix(c,BC[i],B[i].w*exp(-dot(q,q)/(B[i].z*B[i].z)));}return c;}
vec3 estudio(vec3 d){float a=atan(d.y,d.x);float k=.5+.5*sin(a*2.+.7+d.z*2.5),j=.5+.5*sin(a*3.-1.+d.z*4.);vec3 c=mix(vec3(.16,.42,.86),vec3(1.05),smoothstep(.12,.62,k));c=mix(c,vec3(.30,.78,.95),.45*smoothstep(.7,1.,j)*(1.-smoothstep(.6,1.,k)));return mix(c,vec3(1.1),smoothstep(.55,1.,d.z));}
void main(){s=uint(gl_FragCoord.x)*1973u+uint(gl_FragCoord.y)*9277u+uint(S)*26699u+1u;rnd();rnd();
 vec2 u=((gl_FragCoord.xy+vec2(rnd(),rnd())-.5)*2.-R)/R.y;vec3 o=vec3(0.,0.,5.),al=vec3(u*(5.-foco)/5.,foco);if(orto>.5){o.xy=u;al.xy=u;}float an=6.2831853*rnd(),rr=sqrt(rnd())*abre;o.xy+=rr*vec2(cos(an),sin(an));vec3 d=normalize(al-o),th=vec3(1.),c=vec3(0.);bool in_=false;int at=-1;
 for(int b=0;b<16;b++){float t=0.;int k=0;bool hit=false;float sg=in_?-1.:1.;if(b==0)t=2.5;
  for(int i=0;i<90;i++){vec3 p=o+d*t;float m;if(in_){m=-um(at,p);k=at;}else m=mp(p,k);if(m<.00025){hit=true;break;}t+=m;if(!in_&&(p.z<-2.2||p.z>3.2||t>9.))break;if(t>9.)break;}
  if(!hit){if(d.z<-.12){float q=(-1.6-o.z)/d.z;c+=th*mix(estudio(d),fundo((o+d*max(q,0.)).xy),smoothstep(.12,.45,-d.z));}else c+=th*estudio(d);break;}
  vec3 p=o+d*t;vec2 e=vec2(.0004,0.);vec3 n=normalize(vec3(um(k,p+e.xyy)-um(k,p-e.xyy),um(k,p+e.yxy)-um(k,p-e.yxy),um(k,p+e.yyx)-um(k,p-e.yyx)));
  if(in_)th*=exp(-t*mix(vec3(3.2,1.15,.32),vec3(.12,3.,4.2),T[k].z)*T[k].y);
  vec3 ax=M[k][2];ax=vec3(M[k][0].z,M[k][1].z,M[k][2].z);ax=normalize(M[k]*vec3(0.,0.,1.));float fl=smoothstep(.96,.995,abs(dot(n,ax)));
  vec3 q=(p-C[k])*M[k];
  if(!in_&&fl>.5&&dot(d,ax)*sign(ax.z)<0.){float g=smoothstep(-1.,1.,dot(q.xy/D[k].x,G[k].xy)+G[k].z);th*=mix(vec3(1.),mix(vec3(.10,.44,.84),vec3(1.,.30,.17),T[k].z),g*G[k].w*(1.-T[k].z));if(T[k].z>.5){c+=th*vec3(1.,.105,.045)*.8;th*=.2;}}
  vec3 nn=n;if(T[k].x>0.&&fl>.5){float z=T[k].x*sqrt(-2.*log(max(rnd(),1e-6)))*fl,y=6.2831853*rnd();vec3 t1=normalize(cross(n,abs(n.x)>.5?vec3(0,1,0):vec3(1,0,0)));nn=normalize(n+z*(cos(y)*t1+sin(y)*cross(n,t1)));}
  if(dot(d,nn)*sg>0.)nn=n;
  vec3 m=nn*sg;float ci=clamp(-dot(d,m),0.,1.),et=in_?ior:1./ior;vec3 rf=refract(d,m,et);float F=.04+.96*pow(1.-ci,5.);if(in_)F=dot(rf,rf)<.01?1.:.04;
  if(rnd()<F){d=reflect(d,m);o=p+n*sg*.0012;}else{d=normalize(rf);o=p-n*sg*.0012;in_=!in_;at=k;}
 }
 O=vec4(min(c,vec3(1.6)),1.);}`;
const hx=h=>[1,3,5].map(i=>(parseInt(h.slice(i,i+2),16)/255)**2.2);
function raio(cv,o){const P=o.pecas,N=P.length,W=cv.width,H=cv.height,g=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false});if(!g||!g.getExtension('EXT_color_buffer_float'))throw Error('sem webgl2 float');g.getExtension('EXT_float_blend');
 const mk=(f)=>{const p=g.createProgram();[[g.VERTEX_SHADER,VS],[g.FRAGMENT_SHADER,f]].forEach(([t,s])=>{const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(h));g.attachShader(p,h)});g.bindAttribLocation(p,0,'a');g.linkProgram(p);return p};
 const A=mk(FS(N)),F=mk('#version 300 es\nprecision highp float;uniform sampler2D t;uniform float n;out vec4 O;void main(){vec3 c=texelFetch(t,ivec2(gl_FragCoord.xy),0).rgb/n;float z=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;O=vec4(pow(min(c,1.),vec3(1./2.2))+z*1.6/255.,1.);}');
 g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
 const tx=g.createTexture();g.bindTexture(g.TEXTURE_2D,tx);g.texStorage2D(g.TEXTURE_2D,1,g.RGBA32F,W,H);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);const fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tx,0);
 g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.useProgram(A);const U=n=>g.getUniformLocation(A,n),S=Math.sin,K=Math.cos,rad=v=>(v||0)*Math.PI/180;
 g.uniform2f(U('R'),W,H);g.uniform1f(U('foco'),o.foco||0);g.uniform1f(U('abre'),o.abre||0);g.uniform1f(U('ior'),o.ior||1.5);g.uniform1f(U('orto'),o.orto?1:0);
 g.uniform3fv(U('C'),P.flatMap(p=>[p.x,p.y,p.z||0]));g.uniform4fv(U('D'),P.flatMap(p=>[p.w,p.h||p.w,p.r,p.t]));g.uniform4fv(U('G'),P.flatMap(p=>p.g||[0,0,0,0]));g.uniform4fv(U('T'),P.flatMap(p=>[p.rug||0,p.tom??1,p.coral?1:0,p.p?1:0]));
 g.uniformMatrix3fv(U('M'),false,P.flatMap(p=>{const[a,b,c]=[rad(p.rx),rad(p.ry),rad(p.rz)],X=[1,0,0,0,K(a),S(a),0,-S(a),K(a)],Y=[K(b),0,-S(b),0,1,0,S(b),0,K(b)],Z=[K(c),S(c),0,-S(c),K(c),0,0,0,1],m=(p,q)=>[0,1,2].flatMap(j=>[0,1,2].map(i=>p[i]*q[j*3]+p[3+i]*q[j*3+1]+p[6+i]*q[j*3+2]));return m(X,m(Y,Z))}));
 const f=o.fundo;['f0','f1','f2'].forEach((n,i)=>g.uniform3fv(U(n),hx(f.c[i])));g.uniform4f(U('fg'),K(rad(f.a))*(f.k||1),S(rad(f.a))*(f.k||1),f.d||0,f.m||.5);const b=[...(o.manchas||[])];while(b.length<4)b.push([0,0,1,0,'#ffffff']);g.uniform4fv(U('B'),b.flatMap(m=>m.slice(0,4)));g.uniform3fv(U('BC'),b.flatMap(m=>hx(m[4])));
 g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);const n=o.n||200;for(let i=0;i<n;i++){g.uniform1i(U('S'),i);g.drawArrays(g.TRIANGLES,0,3);if(i%4==3)g.finish()}
 g.disable(g.BLEND);g.bindFramebuffer(g.FRAMEBUFFER,null);g.useProgram(F);g.uniform1f(g.getUniformLocation(F,'n'),n);g.drawArrays(g.TRIANGLES,0,3);g.finish();if(g.getError())throw Error('webgl')}
