// Biblioteca de desenho à mão (rough.js 4.6.6). Seeds fixas = resultado reproduzível.
const NS='http://www.w3.org/2000/svg';
const INK='#202024',RED='#CC0000',YEL='#FFD700',BLU='#263C89',PAPER='#F5EDE2';
let _s=7;function rnd(){_s=(_s*16807)%2147483647;return (_s-1)/2147483646}
function seed(n){_s=n}
function el(n,a,p){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);(p||svg).appendChild(e);return e}
let svg,rc,defs;
function init(){
  svg=document.getElementById('c');rc=rough.svg(svg);
  defs=el('defs',{});
  // giz: falhas de cera + borda que treme
  defs.innerHTML=`
  <filter id="chalk" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="w"/>
    <feDisplacementMap in="SourceGraphic" in2="w" scale="3.2" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="11" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.6 2.15" result="m"/>
    <feComposite in="d" in2="m" operator="in"/>
  </filter>
  <filter id="chalkSoft" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="5" result="w"/>
    <feDisplacementMap in="SourceGraphic" in2="w" scale="2.4" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="21" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.8 1.9" result="m"/>
    <feComposite in="d" in2="m" operator="in"/>
  </filter>
  <filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="3" seed="2"/>
    <feColorMatrix values="0 0 0 0 .45  0 0 0 0 .36  0 0 0 0 .25  0 0 0 .22 0"/></filter>
  <radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset="65%" stop-color="#8a6a40" stop-opacity="0"/><stop offset="100%" stop-color="#8a6a40" stop-opacity=".22"/></radialGradient>`;
  el('rect',{width:1080,height:1350,fill:PAPER});
  el('rect',{width:1080,height:1350,filter:'url(#paper)'});
  el('rect',{width:1080,height:1350,fill:'url(#vig)'});
}
// grupo com giz
let SHIFT=0;function G(filter,opacity){return el('g',{filter:'url(#'+(filter||'chalk')+')',opacity:opacity||1,transform:'translate(0 '+SHIFT+')'})}
// aplica um nó do rough no grupo
function add(g,node){g.appendChild(node);return node}
// traço de mão: 2 passadas
function line(g,x1,y1,x2,y2,o){o=o||{};const c=o.stroke||INK,w=o.w||6,s=o.seed||Math.floor(rnd()*9999);
  for(let i=0;i<(o.passes||2);i++)add(g,rc.line(x1,y1,x2,y2,{stroke:c,strokeWidth:w*(i?0.55:1),roughness:o.r||1.3,bowing:o.b||1.5,seed:s+i*7,strokeLineDash:o.dash}))}
function path(g,d,o){o=o||{};const c=o.stroke||INK,w=o.w||6,s=o.seed||Math.floor(rnd()*9999);
  for(let i=0;i<(o.passes||2);i++)add(g,rc.path(d,{stroke:c,strokeWidth:w*(i?0.55:1),roughness:o.r||1.2,bowing:1,seed:s+i*5,fill:'none',strokeLineDash:o.dash}))}
function ellipse(g,cx,cy,w,h,o){o=o||{};const s=o.seed||Math.floor(rnd()*9999);
  for(let i=0;i<(o.passes||2);i++)add(g,rc.ellipse(cx+i*3,cy-i*2,w+i*8,h+i*5,{stroke:o.stroke||INK,strokeWidth:(o.w||6)*(i?0.6:1),roughness:o.r||1.5,bowing:1,seed:s+i*3,fill:i?undefined:(o.fill||undefined),fillStyle:o.fillStyle||'solid'}))}
function rect(g,x,y,w,h,o){o=o||{};const s=o.seed||Math.floor(rnd()*9999);
  for(let i=0;i<(o.passes||2);i++)add(g,rc.rectangle(x,y,w,h,{stroke:o.stroke||INK,strokeWidth:(o.w||5)*(i?0.6:1),roughness:o.r||1.4,bowing:1.2,seed:s+i*4,fill:i?undefined:o.fill,fillStyle:o.fillStyle||'solid'}))}
function arrowHead(g,x,y,ang,o){o=o||{};const L=o.len||38;for(const d of [0.5,-0.5]){line(g,x,y,x+L*Math.cos(ang+Math.PI+d),y+L*Math.sin(ang+Math.PI+d),{stroke:o.stroke||RED,w:o.w||7,passes:2,r:0.8})}}
// seta curva (bezier) com ponta
function arrow(g,x1,y1,cx,cy,x2,y2,o){o=o||{};path(g,`M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}`,{stroke:o.stroke||RED,w:o.w||7,seed:o.seed});
  const ang=Math.atan2(y2-cy,x2-cx);arrowHead(g,x2,y2,ang,o)}
// texto com letras irregulares (rotação ±2°, desloc. ±2px)
function text(g,str,x,y,o){o=o||{};
  const t=el('text',{x,y,'font-family':o.font||'Kalam','font-weight':o.weight||700,'font-size':o.size||44,fill:o.fill||INK,'text-anchor':o.anchor||'start'},g);
  const n=str.length,rot=[],dy=[];for(let i=0;i<n;i++){rot.push((rnd()*4-2).toFixed(2));dy.push((rnd()*4-2).toFixed(1))}
  t.setAttribute('rotate',rot.join(' '));t.setAttribute('dy',dy.join(' '));t.textContent=str;return t}
// marca-texto amarelo
function marker(g,x,y,w,h,o){add(g,rc.rectangle(x,y,w,h,{stroke:'none',fill:YEL,fillStyle:'hachure',hachureGap:5,fillWeight:5,hachureAngle:-8,roughness:1.8,seed:(o&&o.seed)||4}))}
// fita adesiva
function tape(g,x,y,w,h,ang){const gg=el('g',{transform:`rotate(${ang} ${x+w/2} ${y+h/2})`},g);add(gg,rc.rectangle(x,y,w,h,{stroke:'#b9a77c',strokeWidth:2,fill:'#e9dcae',fillStyle:'solid',roughness:1.2,seed:9}));}
function logo(x,y,w){ // recorte do logo (conteúdo ocupa y 300..920 de 1254)
  const s=w/1254,cy=300,ch=620;
  const cp=el('clipPath',{id:'lc'},defs);el('rect',{x:x,y:y,width:w,height:ch*s},cp);
  defs.insertAdjacentHTML('beforeend','<filter id="lw" color-interpolation-filters="sRGB"><feComponentTransfer><feFuncR type="linear" slope="1.08"/><feFuncG type="linear" slope="1.16"/><feFuncB type="linear" slope="1.28"/></feComponentTransfer></filter>');
  el('image',{filter:'url(#lw)',href:'../logo.png',x:x-0*s,y:y-cy*s,width:w,height:w,'clip-path':'url(#lc)',style:'mix-blend-mode:multiply'});
  return ch*s}
async function fontsReady(){await Promise.all(['700 40px Kalam','400 40px Caveat','700 40px Caveat','400 40px GochiHand'].map(f=>document.fonts.load(f)));await document.fonts.ready}
