// All domain content comes exclusively from assets/design/brief-gtfs.md.
import fs from 'node:fs';
import {createFont,lettering,toSVG} from './lettering.mjs';
const root=new URL('.',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const font=createFont(read('vendor/HersheySans1.svg'));
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const fontData=fs.readFileSync(new URL('../fonts/WaitingfortheSunrise.ttf',root)).toString('base64');
const notice=read('vendor/NOTICE-hershey.txt')+'\n'+read('../fonts/OFL-waitingforthesunrise.txt');
const out=[];
function text(s,x,y,size=29,{color='#202024',weight=400,family='Arial',anchor='start'}={}){out.push(`<text x="${x}" y="${y}" font-size="${size}" font-family="${family}" font-weight="${weight}" text-anchor="${anchor}" fill="${color}">${esc(s)}</text>`);}
function lines(list,x,y,size=29,step=37,options={}){list.forEach((s,i)=>text(s,x,y+i*step,size,options));}
function hand(s,x,y,size=85,max=2100,color='#202024'){
 let r=lettering(s,{font,x,y,size,weight:Math.max(1.8,size*.022)});
 if(r.width>max)r=lettering(s,{font,x,y,size:size*max/r.width,weight:Math.max(1.8,size*.022)});
 out.push(`<g aria-label="${esc(s)}">${toSVG(r,{color})}</g>`);
}
function stroke(d,color='#202024',width=2.3,arrow=false){out.push(`<g fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"><path d="${d}" ${arrow?'marker-end="url(#arrow)"':''}/><path opacity=".24" transform="translate(.9 -.6)" d="${d}"/></g>`);}
function box(x,y,w,h){stroke(`M${x} ${y+2} Q${x+w*.5} ${y-2} ${x+w} ${y+1} L${x+w-1} ${y+h} Q${x+w*.5} ${y+h+3} ${x+1} ${y+h-1} Z`);}
function table({x,y,name,count,question,example,h=300}){
 box(x,y,500,h);
 text(name,x+22,y+44,34,{family:'Consolas,monospace',weight:700});
 text(count,x+478,y+43,25,{color:'#CC0000',anchor:'end'});
 lines(question,x+22,y+88,34,37,{family:'Sunrise'});
 lines(example,x+22,y+168,28,39,{family:'Arial'});
}
hand('Como o GTFS se liga',70,107,94);
text('Tabelas, chaves e o tratamento no Como Usar SP',80,169,45,{family:'Sunrise'});
text('MATERIAL DE ESTUDO',2475,91,25,{anchor:'end',color:'#CC0000'});
hand('1. Tabelas e chaves',80,237,64,1300,'#CC0000');
// Main table chain, with join keys exactly as specified in the briefing.
table({x:80,y:275,name:'routes.txt',count:'1.367',question:['Quais linhas existem?'],example:['METRÔ L1','TUCURUVI - JABAQUARA','route_type 1 (metrô)']});
table({x:700,y:275,name:'trips.txt',count:'2.268',question:['Quais viagens e sentidos?'],example:['METRÔ L1-0','sentido Tucuruvi','shape_id 17838']});
table({x:1320,y:275,name:'stop_times.txt',count:'99.217 linhas',question:['Por onde passa,','em que ordem?'],example:['04:00:00 → 18852','04:01:52 → 18851','04:03:44 → 18853']});
table({x:1940,y:275,name:'stops.txt',count:'22.277',question:['O que é cada código?'],example:['18852  Jabaquara','18851  Conceição','18853  São Judas']});
for(const [x,key]of [[580,'route_id'],[1200,'trip_id'],[1820,'stop_id']]){
 stroke(`M${x+5} 421 Q${x+60} 417 ${x+110} 421`,'#CC0000',3,true);
 text(key,x+60,393,24,{family:'Consolas,monospace',anchor:'middle',color:'#CC0000'});
}
// Both lower tables branch from trips, never from stop_times.
stroke('M950 577 Q948 628 950 690','#CC0000',3,true);
text('trip_id',974,642,27,{family:'Consolas,monospace',color:'#CC0000'});
stroke('M1090 577 L1090 602 Q1090 627 1120 627 L1540 627 Q1570 627 1570 652 L1570 690','#CC0000',3,true);
text('shape_id',1330,610,27,{family:'Consolas,monospace',color:'#CC0000'});
table({x:700,y:695,h:235,name:'frequencies.txt',count:'40.316 linhas',question:['De quanto em quanto tempo?'],example:['04h: 900 s (15 min)','07h: 60 s (1 min)']});
table({x:1320,y:695,h:235,name:'shapes.txt',count:'cerca de 60 MB',question:['Qual o desenho do caminho?'],example:['coordenadas com','distância acumulada']});
text('route_type',85,733,30,{family:'Consolas,monospace',color:'#CC0000'});
lines(['1  metrô','2  trem','3  ônibus'],85,783,32,45);
text('Exemplo real: Linha 1-Azul',1945,734,34,{family:'Sunrise'});
lines(['As setas mostram as chaves','que ligam as tabelas.'],1945,786,29,40);
stroke('M80 968 Q1260 971 2470 966','#202024',1.4);
hand('2. Como tratamos',80,1037,64,1400,'#CC0000');
const steps=[
 {title:'Ler e guardar',body:['gtfs.py · carregar','Horários → segundos','desde o início da viagem.']},
 {title:'Conferir',body:['validar','Rotas, viagens e paradas','referenciadas existem.','0 erros de integridade.']},
 {title:'Corrigir',body:['Metrô e trem (ADR-012):','112 s × 22 trechos (L1).','Distância do traçado','÷ velocidade comercial.','Velocidades: imprensa','ou estimadas.','Ônibus: tempo do feed.']},
 {title:'Completar',body:['transporte.json','Baldeações a pé','(tempos estimados)','e apelidos de estações.']},
 {title:'Montar o grafo',body:['NetworkX','Menor tempo: Dijkstra.']},
 {title:'Responder',body:['Caminho + tempo estimado','+ tarifa.','Tarifa: tarifas.json,','não o feed.']},
];
steps.forEach((step,i)=>{
 const x=80+i*400;
 hand(String(i+1),x,1104,48,50,'#CC0000');
 text(step.title,x+49,1102,32,{weight:700});
 lines(step.body,x,1151,27,34);
 if(i<5)stroke(`M${x+350} 1090 L${x+386} 1090`,'#CC0000',2.3,true);
});
stroke('M80 1412 Q1260 1415 2470 1410','#202024',1.4);
hand('O que não usamos ou não sabemos',80,1467,56,1900,'#CC0000');
text('calendar.txt',80,1510,27,{family:'Consolas,monospace',weight:700});
lines(['Só conferimos se existe; sem separar','dia útil de fim de semana.'],80,1545,27,33);
text('fare_attributes / fare_rules',930,1510,27,{family:'Consolas,monospace',weight:700});
text('Não usados.',930,1545,28);
text('Status operacional',1800,1510,29,{weight:700});
lines(['O feed não diz se uma linha','está parada.'],1800,1545,27,33);
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1620" viewBox="0 0 2560 1620" role="img" aria-labelledby="title desc">
<title id="title">Como o GTFS se liga e como tratamos os dados</title>
<desc id="desc">Material de estudo baseado exclusivamente no briefing do projeto: seis tabelas ligadas por suas chaves, seis etapas de tratamento e limitações de uso.</desc>
<metadata>${esc(notice)}</metadata>
<style>@font-face{font-family:Sunrise;src:url(data:font/ttf;base64,${fontData})}text{font-kerning:normal}</style>
<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L8 4.5 L0 9" fill="none" stroke="#CC0000" stroke-width="2"/></marker>
<filter id="graphite" x="-4%" y="-15%" width="108%" height="130%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="7" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .3 .7" result="mask"/><feComposite in="SourceGraphic" in2="mask" operator="in"/></filter>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".65" numOctaves="3" seed="6"/><feColorMatrix values="0 0 0 0 .4 0 0 0 0 .32 0 0 0 0 .2 0 0 0 .045 0"/></filter></defs>
<rect width="2560" height="1620" fill="#F5EDE2"/><rect width="2560" height="1620" filter="url(#paper)"/>
${out.join('\n')}</svg>`;
fs.mkdirSync(new URL('../../estudo/',root),{recursive:true});
fs.writeFileSync(new URL('../../estudo/gtfs-relacoes.svg',root),svg);
console.log('Generated estudo/gtfs-relacoes.svg (2560×1620).');
