// Editorial diagrams, based on fatos.md and the trajectory branch of assistente.py.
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
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
function hand(s,x,y,size=138,max=955,color='#202024',font=sans){let r=lettering(s,{font,x,y,size,weight:Math.max(2,size*.027)});if(r.width>max)r=lettering(s,{font,x,y,size:size*max/r.width,weight:Math.max(2,size*.027)});return `<g aria-label="${esc(s)}">${toSVG(r,{color})}</g>`;}
function text(s,x,y,size=50,{color='#202024',note=false,anchor='start'}={}){return `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${note?'Reenie':'Sunrise'}" font-size="${size}" fill="${color}" opacity=".90" stroke="${color}" stroke-width="${note?'.35':'1.05'}" paint-order="stroke fill" stroke-linejoin="round" filter="url(#graphite)">${esc(s)}</text>`;}
function line(d,color='#202024',w=3){return `<g fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path d="${d}"/><path d="${d}" opacity=".24" transform="translate(.8 -.7)"/></g>`;}
const arrow=(d,head,color='#CC0000',w=3.5)=>line(d+' '+head,color,w);
function box(id,x,y,w,h){return `<g data-node="${id}">`+line(`M${x} ${y+2} Q${x+w*.5} ${y-2} ${x+w} ${y+1} L${x+w-1} ${y+h} Q${x+w*.5} ${y+h+3} ${x+1} ${y+h-1} Z`)+'</g>';}
const paper='<rect width="1080" height="1350" fill="#F5EDE2"/><rect width="1080" height="1350" filter="url(#paper)"/><rect width="1080" height="1350" fill="url(#vignette)"/>';
function header(a,b,support){return paper+hand('Dia 3',70,120,75,250,'#CC0000',script)+line('M70 140 Q150 148 250 136','#CC0000')+logo+hand(a,65,285)+hand(b,65,402,138,955,'#CC0000')+line('M73 447 Q450 458 920 442','#CC0000',4)+text(support,70,510,47);}
// Check that the grouped steps and external roles are still grounded in source.
const facts=read('../../posts/06-dia-3-primeira-conversa/fatos.md');
const graph=read('../../../backend/app/graphs/assistente.py');
for(const node of ['entender','planejar','tarifar','validar','responder'])assert(graph.includes(`g.add_node("${node}"`),'Missing actual graph stage: '+node);
assert(facts.includes('Amazon Bedrock')&&facts.includes('Langfuse')&&facts.includes('[endereço]'));
// HERO sketch: person sends into a graph; the three internal phases follow a
// vertical pencil spine. A return arrow leaves the writing phase for the person.
let hero=header('IA escreve.','Código confere.','Uma mensagem, papéis diferentes dentro do grafo.');
hero+=box('pessoa',395,560,290,90)+text('Pessoa',540,621,65,{anchor:'middle'});
hero+=arrow('M540 652 Q539 700 540 747','M540 747 L528 727 M540 747 L552 727');
hero+=text('envia',560,707,49,{note:true,color:'#CC0000'});
hero+=box('grafo',100,750,880,420)+hand('Grafo',405,832,88,300);
hero+=line('M210 888 Q208 990 210 1112','#CC0000',4);
for(const y of [910,1000,1090])hero+=`<circle cx="210" cy="${y}" r="11" fill="#F5EDE2" stroke="#CC0000" stroke-width="3"/>`;
hero+=hand('IA',255,928,90,150,'#CC0000')+text('entende',550,923,58);
hero+=hand('código',255,1018,80,260)+text('calcula + confere',550,1013,48);
hero+=hand('IA',255,1108,90,150,'#CC0000')+text('escreve',550,1103,58);
hero+=arrow('M982 1100 Q1015 1100 1015 1070 L1015 635 Q1015 605 980 605 L688 605','M688 605 L708 593 M688 605 L708 617');
hero+=text('responde',785,584,49,{note:true,color:'#CC0000'});
hero+=text('O texto da IA também passa por conferência.',70,1250,47);
hero+=text('A conferência não pega todo erro.',70,1310,46);
// COMMUNICATION sketch: five grouped nodes. The trajectory stages are plain
// text inside Grafo, not separate service nodes or a claim about all branches.
let comm=header('Por onde passa','uma mensagem','Uma mensagem de trajeto, passo a passo.');
comm+=box('pessoa',150,555,230,105)+text('Pessoa',265,622,61,{anchor:'middle'});
comm+=box('grafo',330,745,420,365)+hand('Grafo',409,810,76,285)+text('LangGraph',540,851,40,{anchor:'middle'});
comm+=text('1. entender',365,910,47,{color:'#CC0000'})+text('IA',665,910,42,{color:'#CC0000'});
comm+=text('2. planejar',365,977,47)+text('tarifar + validar',365,1027,44);
comm+=text('3. responder',365,1085,47,{color:'#CC0000'})+text('IA',665,1085,42,{color:'#CC0000'});
comm+=box('bedrock',800,560,230,170)+text('Amazon',915,618,53,{anchor:'middle'})+text('Bedrock',915,673,53,{anchor:'middle'})+text('IA',915,716,41,{anchor:'middle',color:'#CC0000'});
comm+=box('dados',55,940,240,150)+text('GTFS',175,998,58,{anchor:'middle'})+text('tarifas',175,1059,56,{anchor:'middle'});
comm+=box('langfuse',735,1200,295,125)+text('Langfuse',882,1257,54,{anchor:'middle'})+text('[endereço]',882,1310,44,{anchor:'middle',color:'#CC0000'});
// One-word edge labels. Bidirectional arrowheads indicate calls and returns.
comm+=arrow('M265 662 L265 690 Q265 704 283 704 L420 704 L420 742','M420 742 L408 722 M420 742 L432 722');
comm+=text('envia',324,686,46,{note:true,color:'#CC0000'});
comm+=arrow('M610 744 L610 628 Q610 605 585 605 L383 605','M383 605 L403 593 M383 605 L403 617');
comm+=text('responde',495,585,46,{note:true,color:'#CC0000'});
comm+=arrow('M752 897 L875 897 Q900 897 900 871 L900 733','M900 733 L888 753 M900 733 L912 753 M752 897 L772 885 M752 897 L772 909');
comm+=text('chama',927,826,48,{note:true,color:'#CC0000'});
comm+=arrow('M480 1112 L480 1143 Q480 1165 455 1165 L201 1165 Q175 1165 175 1139 L175 1093','M175 1093 L163 1113 M175 1093 L187 1113 M480 1112 L468 1132 M480 1112 L492 1132');
comm+=text('consulta',322,1145,48,{note:true,color:'#CC0000'});
comm+=arrow('M680 1112 L680 1232 Q680 1255 703 1255 L732 1255','M732 1255 L712 1243 M732 1255 L712 1267');
comm+=text('registra',496,1220,48,{note:true,color:'#CC0000'});
comm+=text('Resumo do fluxo de trajeto.',65,1290,40);
comm+=text('Texto da IA também é conferido.',65,1330,40);
// Export standalone SVG sources in the design directory; render only this post.
for(const [name,body]of [['hero',hero],['comunicacao',comm]]){
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350"><style>${css}</style>${defs}${body}</svg>`;
 fs.writeFileSync(new URL(`post06-${name}.svg`,root),svg);
}
console.log('Generated post06-hero.svg and post06-comunicacao.svg; communication has five nodes.');
