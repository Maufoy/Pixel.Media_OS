// Ícones da Pixel: grade 24, cantos retos, um pixel coral de 6 (4 na conversa).
const IC={
anuncio:['Anúncio','M0 7H6V4H11V1H16V19H11V16H6V13H0ZM1 15H4V18H8V23H1Z',[18,7,6]],
publico:['Público','M5 10H19V14H23V23H1V14H5Z',[9,2,6]],
conversa:['Conversa','M0 1H24V17H12V20H8V23H4V17H0ZM4 7V11H8V7ZM10 7V11H14V7Z M16 7V11H20V7Z',[16,7,4]],
resultado:['Resultado','M0 16H6V24H0ZM9 11H15V24H9ZM18 8H24V24H18Z',[18,0,6]],
video:['Vídeo','M0 0H24V16H16V24H0ZM7 4V16H9V14.5H11V13H13V11.5H15V8.5H13V7H11V5.5H9V4Z',[18,18,6]],
site:['Site','M0 0H24V5H0ZM0 7H24V16H16V24H0Z',[18,18,6]],
venda:['Venda','M0 1H6V5H24V15H3V4H0ZM4 17H10V23H4Z',[17,17,6]],
sistema:['Sistema','M0 0H11V11H0ZM13 0H24V11H13ZM0 13H11V24H0Z',[13,13,6]]};
const ico=(k,w,c,px,e='bloco')=>{const[,d,[x,y,s]]=IC[k],P=`<rect x=${x} y=${y} width=${s} height=${s} fill="${px}"/>`;
 return e=='linha'?`<svg width=${w} height=${w} viewBox="-.8 -.8 25.6 25.6"><path d="${d}" fill=none stroke="${c}" stroke-width=1.6 stroke-linejoin=miter />${P}</svg>`
 :e=='selo'?`<svg width=${w} height=${w} viewBox="0 0 44 44"><path fill="${c}" d="M0 0H44V44H0Z"/><g transform="translate(10 10)"><path fill-rule=evenodd fill="#f6faff" d="${d}"/>${P}</g></svg>`
 :`<svg width=${w} height=${w} viewBox="0 0 24 24"><path fill-rule=evenodd fill="${c}" d="${d}"/>${P}</svg>`};
