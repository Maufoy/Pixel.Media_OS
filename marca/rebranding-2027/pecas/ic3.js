// Ícones limpos, grade 24. Cada um é uma lista de polígonos (o preenchimento par-ímpar abre os furos).
const arc=(cx,cy,r,a,b,n=28)=>[...Array(n+1)].map((_,i)=>{const t=(a+(b-a)*i/n)*Math.PI/180;return[cx+r*Math.cos(t),cy+r*Math.sin(t)]});
const q=(x,y,w,h)=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h]];
const PG={
anuncio:['Anúncio',[[[1,8],[8,8],[19,2],[19,20],[8,14],[1,14]],[[4,16],[9,16],[11,22.5],[6,22.5]],q(21,8,3,6)]],
publico:['Público',[arc(12,6.5,5,0,360,40).slice(0,-1),[...arc(12,23,10,180,360),]]],
conversa:['Conversa',[[[1,2],[23,2],[23,17],[12,17],[6,23],[6,17],[1,17]],q(5.5,8,3.4,3.4),q(10.3,8,3.4,3.4),q(15.1,8,3.4,3.4)]],
resultado:['Resultado',[q(1,15,6,8),q(9,9,6,14),q(17,1,6,22)]],
video:['Vídeo',[[[4,1],[22.5,12],[4,23]]]],
site:['Site',[[[2,2],[23,10],[14,14],[10,23]]]],
venda:['Venda',[[[2,8],[22,8],[22,23],[2,23]],[[6.5,8],...arc(12,6.5,5.5,180,360),[17.5,8],[14.8,8],...arc(12,6.5,2.8,360,180),[9.2,8]]]],
sistema:['Sistema',[q(1,1,10,10),q(13,1,10,10),q(1,13,10,10),q(13,13,6,6)]]};
const dp=p=>p.map(a=>'M'+a.map(v=>v.map(n=>+n.toFixed(2)).join(' ')).join('L')+'Z').join('');
const gl=(k,w,c,st='')=>`<svg width=${w} height=${w} viewBox="0 0 24 24" style="overflow:visible;${st}"><path fill-rule=evenodd fill="${c}" d="${dp(PG[k][1])}"/></svg>`;
