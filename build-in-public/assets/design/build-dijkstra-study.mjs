// Standalone teaching carousel, based solely on brief-dijkstra.md.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createFont,lettering,toSVG} from './lettering.mjs';
const root=new URL('.',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const a3=read('post01-A3.html');
const css=a3.match(/<style>([\s\S]*?)<\/style>/)[1];
const defs=a3.match(/<defs>[\s\S]*?<\/defs>/)[0];
const header=a3.match(/<\/defs>([\s\S]*?)<g fill="#202024" filter="url\(#graphite\)">/)[1];
const logo=header.slice(header.indexOf('<svg x="798"')).replace('x="798" y="42" width="212" height="135"','x="855" y="20" width="160" height="102"');
const sans=createFont(read('vendor/HersheySans1.svg')),script=createFont(read('vendor/HersheyScript1.svg'));
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const paper='<rect width="1080" height="1350" fill="#F5EDE2"/><rect width="1080" height="1350" filter="url(#paper)"/><rect width="1080" height="1350" fill="url(#vignette)"/>';
function hand(s,x,y,size=105,max=950,color='#202024',font=sans){let r=lettering(s,{font,x,y,size,weight:Math.max(2,size*.027)});if(r.width>max)r=lettering(s,{font,x,y,size:size*max/r.width,weight:Math.max(2,size*.027)});return `<g aria-label="${esc(s)}">${toSVG(r,{color})}</g>`;}
function text(s,x,y,size=43,{color='#202024',weight=400,anchor='start',family='Arial'}={}){return `<text x="${x}" y="${y}" font-family="${family}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${esc(s)}</text>`;}
function lines(ss,x,y,size=43,step=45,options={}){return ss.map((s,i)=>text(s,x,y+i*step,size,options)).join('');}
function stroke(d,color='#202024',width=4){return `<g fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path d="${d}"/><path opacity=".24" transform="translate(.8 -.7)" d="${d}"/></g>`;}
const points={A:[100,70],B:[370,10],C:[650,125],D:[940,70]};
const edges=[['A','B',2,235,15],['A','C',5,365,140],['B','C',1,560,78],['B','D',7,690,15],['C','D',2,815,140]];
// Confirm the briefing's cumulative costs by relaxing each resolved point.
const costs={A:0,B:Infinity,C:Infinity,D:Infinity};
for(const [i,node]of ['A','B','C','D'].entries()){
 for(const [a,b,w]of edges)if(a===node)costs[b]=Math.min(costs[b],costs[a]+w);
 assert.deepEqual([costs.B,costs.C,costs.D],[[2,5,Infinity],[2,3,9],[2,3,5],[2,3,5]][i]);
}
assert.equal(edges.find(e=>e[0]==='A'&&e[1]==='B')[2]+edges.find(e=>e[0]==='B'&&e[1]==='C')[2]+edges.find(e=>e[0]==='C'&&e[1]==='D')[2],5);
function graph(y,current,final=false){
 let s='';
 for(const [a,b,w,lx,ly]of edges){
  const [ax,ay]=points[a],[bx,by]=points[b],dx=bx-ax,dy=by-ay,len=Math.hypot(dx,dy),ux=dx/len,uy=dy/len;
  const start=[ax+ux*39,ay+y+uy*39],end=[bx-ux*40,by+y-uy*40];
  const selected=final&&['AB','BC','CD'].includes(a+b),color=selected?'#CC0000':'#202024';
  s+=stroke(`M${start.join(' ')} L${end.join(' ')}`,color,selected?6:4);
  const left=[end[0]-ux*14-uy*8,end[1]-uy*14+ux*8],right=[end[0]-ux*14+uy*8,end[1]-uy*14-ux*8];
  s+=stroke(`M${left.join(' ')} L${end.join(' ')} L${right.join(' ')}`,color,3.5);
  s+=`<rect x="${lx-25}" y="${y+ly-38}" width="50" height="48" fill="#F5EDE2"/>`+text(String(w),lx,y+ly,44,{color,weight:600,anchor:'middle'});
 }
 for(const [node,[x,dy]]of Object.entries(points)){
  const py=y+dy,color=node===current?'#CC0000':'#202024';
  const d=`M${x-32} ${py} Q${x-32} ${py-32} ${x} ${py-32} Q${x+33} ${py-32} ${x+32} ${py} Q${x+32} ${py+33} ${x} ${py+32} Q${x-33} ${py+33} ${x-32} ${py} Z`;
  s+=`<path d="${d}" fill="#F5EDE2"/>`+stroke(d,color,node===current?7:3.5)+text(node,x,py+19,55,{color,weight:600,anchor:'middle'});
 }
 s+=text('origem',100,y+138,40,{anchor:'middle'})+text('destino',940,y+138,40,{anchor:'middle'});
 return s;
}
// The acute above "é" needs its own vertical space below the upper C.
// Slightly smaller lettering leaves both lines distinct without moving body text.
function common(page){return paper+logo+hand('Dia 2',65,83,65,230,'#CC0000',script)+text(`${page}/2`,740,80,42,{color:'#CC0000'})+hand('Como o caminho',65,175,95)+hand('é escolhido',65,280,95,950,'#CC0000')+text('Algoritmo de Dijkstra, passo a passo',65,330,47,{family:'Sunrise'});}
let first=common(1);
first+=lines(['O que é: uma receita para achar o caminho','de menor custo num mapa de pontos e ligações.','Regra: resolva o ponto pendente mais barato.','Veja se passar por ele barateia um vizinho.'],65,385,43,45);
first+=text('1. Começo em A',65,565,48,{weight:600})+graph(605,'A');
first+=lines(['Começo em A (custo 0). Vejo os vizinhos:','B = 2, C = 5. D ainda desconhecido.'],65,810,44,45);
first+=text('2. Resolvo B',65,915,48,{weight:600})+graph(955,'B');
first+=lines(['Resolvo B, o mais barato (2). Por B:','C cai de 5 para 3; D = 9.'],65,1160,44,45);
first+=text('Usamos Dijkstra da biblioteca NetworkX.',65,1250,40);
first+=text('Exemplo ilustrativo • custos sem unidade',65,1290,40);
first+=text('Círculo vermelho = ponto resolvido.',65,1330,40,{color:'#CC0000'});
let second=common(2);
second+=lines(['Dijkstra busca o menor custo num mapa.','Resolva o ponto pendente mais barato.','Veja se passar por ele barateia um vizinho.'],65,385,43,45);
second+=text('3. Resolvo C',65,535,48,{weight:600})+graph(575,'C');
second+=lines(['Resolvo C (3). Por C:','D cai de 9 para 5.'],65,780,44,45);
second+=text('4. Chego em D',65,885,48,{weight:600})+graph(925,'D',true);
second+=lines(['Chego em D (5). Melhor caminho:','A → B → C → D.'],65,1130,44,45);
second+=text('Mais paradas, menos custo.',65,1230,46,{weight:600});
second+=text('No Como Usar SP: tempo estimado, em segundos.',65,1275,41);
second+=text('Exemplo ilustrativo • custos sem unidade',65,1320,40);
fs.mkdirSync(new URL('../../estudo/',root),{recursive:true});
fs.mkdirSync(new URL('.audit/',root),{recursive:true});
for(const [i,content]of [first,second].entries()){
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350"><style>${css}</style>${defs}${content}</svg>`;
 fs.writeFileSync(new URL(`.audit/dijkstra-${i+1}.svg`,root),svg);
}
console.log('Generated two Dijkstra teaching slides. Relaxations and final cost 5 verified.');
