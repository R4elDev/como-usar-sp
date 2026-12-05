// The only factual source for these images is post 07's fatos.md.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createFont,lettering,toSVG} from './lettering.mjs';
const root=new URL('.',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const a3=read('post01-A3.html');
const css=a3.match(/<style>([\s\S]*?)<\/style>/)[1];
const defs=a3.match(/<defs>[\s\S]*?<\/defs>/)[0];
const oldHeader=a3.match(/<\/defs>([\s\S]*?)<g fill="#202024" filter="url\(#graphite\)">/)[1];
const logo=oldHeader.slice(oldHeader.indexOf('<svg x="798"'));
const sans=createFont(read('vendor/HersheySans1.svg')),script=createFont(read('vendor/HersheyScript1.svg'));
const facts=read('../../posts/07-dia-4-avaliar-e-mostrar/fatos.md');
for(const expected of ['16 de 16','12 de 12','2 erros perdidos','leitura manual','regra em código','notas são sinal, não bloqueio'])assert(facts.includes(expected),'Recheck factual source: '+expected);
const quote='Embarque e desembre em Trianon-masp';
assert(facts.includes(quote),'Preserve the actual wrong sentence verbatim');
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
function hand(s,x,y,size=138,max=955,color='#202024',font=sans){let r=lettering(s,{font,x,y,size,weight:Math.max(2,size*.027)});if(r.width>max)r=lettering(s,{font,x,y,size:size*max/r.width,weight:Math.max(2,size*.027)});return `<g aria-label="${esc(s)}">${toSVG(r,{color})}</g>`;}
function text(s,x,y,size=50,{color='#202024',note=false,anchor='start'}={}){return `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${note?'Reenie':'Sunrise'}" font-size="${size}" fill="${color}" opacity=".90" stroke="${color}" stroke-width="${note?'.35':'1.05'}" paint-order="stroke fill" stroke-linejoin="round" filter="url(#graphite)">${esc(s)}</text>`;}
function line(d,color='#202024',w=3){return `<g fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path d="${d}"/><path d="${d}" opacity=".24" transform="translate(.8 -.7)"/></g>`;}
function box(x,y,w,h){return line(`M${x} ${y+2} Q${x+w*.5} ${y-2} ${x+w} ${y+1} L${x+w-1} ${y+h} Q${x+w*.5} ${y+h+3} ${x+1} ${y+h-1} Z`);}
const paper='<rect width="1080" height="1350" fill="#F5EDE2"/><rect width="1080" height="1350" filter="url(#paper)"/><rect width="1080" height="1350" fill="url(#vignette)"/>';
function header(a,b,support){return paper+hand('Dia 4',70,120,75,250,'#CC0000',script)+line('M70 140 Q150 148 250 136','#CC0000')+logo+hand(a,65,285)+hand(b,65,402,138,955,'#CC0000')+line('M73 447 Q450 458 920 442','#CC0000',4)+text(support,70,510,47);}
// HERO: the passing rule score leads to the actual erroneous sentence, then
// to the human discovery. The typo is a deliberate faithful quote, not new copy.
let hero=header('Passou nas regras.','Ainda tinha erro.','A leitura humana encontrou o erro.');
// Hershey's slash has a descender; keep it clear of the caption below.
hero+=hand('16/16',90,725,225,880);
hero+=text('cenários aprovados nas regras',95,843,53);
hero+=line('M900 755 Q1010 755 1010 850 L1010 918 Q1010 942 976 957 M976 957 L997 954 M976 957 L984 936','#CC0000',3.7);
hero+=text('passou',855,905,58,{note:true,color:'#CC0000'});
hero+=text('ILUSTRAÇÃO EDITORIAL',95,918,40);
hero+=box(80,945,890,175);
hero+=text('“Embarque e desembre',110,1010,58)+text('em Trianon-masp”',110,1080,58);
hero+=text('destino',758,1090,48,{note:true,color:'#CC0000'})+line('M750 1080 Q670 1050 570 1075 M570 1075 L591 1062 M570 1075 L593 1082','#CC0000',3);
hero+=text('Quem achou: leitura humana.',540,1225,60,{anchor:'middle'});
hero+=text('Primeira rodada; amostra pequena.',540,1300,47,{anchor:'middle'});
// Three connected comparison layers. This spine groups assessments; it is not
// an invented execution pipeline or a statement that the judge blocks output.
let layers=header('Três camadas','de conferência','O que cada camada pegou e deixou passar.');
layers+=text('ILUSTRAÇÃO EDITORIAL',70,565,40);
layers+=line('M105 650 Q102 898 105 1170','#CC0000',4);
const cards=[
 {name:'Regras',y:590,titleY:650,lines:[
  ['Agora barra: embarcar no destino.',705,45,'#202024'],
  ['Antes passou: texto errado, com 16/16.',760,45,'#CC0000'],
 ]},
 {name:'Juiz',y:840,titleY:900,lines:[
  ['Calibração inicial: 12/12.',955,45,'#202024'],
  ['Passou: erro real; v2 perdeu 2 erros.',1005,45,'#CC0000'],
  ['Notas são sinal, não bloqueio; v2 descartada.',1048,40,'#202024'],
 ]},
 {name:'Leitura humana',y:1110,titleY:1170,lines:[
  ['Achou: embarcar no destino.',1225,45,'#202024'],
  ['Limite: não dá para ler todas as respostas.',1275,45,'#CC0000'],
 ]},
];
for(const card of cards){
 const h=card.name==='Juiz'?225:205;
 layers+=`<g data-layer="${esc(card.name)}">`+box(145,card.y,880,h);
 layers+=line(`M105 ${card.titleY} L143 ${card.titleY}`,'#CC0000',3);
 layers+=`<circle cx="105" cy="${card.titleY}" r="12" fill="#F5EDE2" stroke="#CC0000" stroke-width="3"/>`;
 layers+=hand(card.name,180,card.titleY,80,800);
 for(const [s,y,size,color]of card.lines)layers+=text(s,180,y,size,{color});
 layers+='</g>';
}
for(const [name,body]of [['hero',hero],['conferencia',layers]]){
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350"><style>${css}</style>${defs}${body}</svg>`;
 fs.writeFileSync(new URL(`post07-${name}.svg`,root),svg);
}
console.log('Generated two post 07 SVGs using fatos.md only, including the stated human-review limit.');
