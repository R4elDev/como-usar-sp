// Day 1 recap. One metaphorical transit line; not a real route or service map.
// Reuse combination C's checked A3 textures, day tag and blended logo.
import fs from 'node:fs';
import {createFont,lettering,toSVG} from './lettering.mjs';
import {getStroke} from './vendor/perfect-freehand.mjs';
const root=new URL('.',import.meta.url);
const read=path=>fs.readFileSync(new URL(path,root),'utf8');
const a3=read('post01-A3.html');
const css=a3.match(/<style>([\s\S]*?)<\/style>/)[1];
const defs=a3.match(/<defs>[\s\S]*?<\/defs>/)[0];
const header=a3.match(/<\/defs>([\s\S]*?)<g fill="#202024" filter="url\(#graphite\)">/)[1];
const font=createFont(read('vendor/HersheySans1.svg'));
const escape=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
function hand(value,x,y,size=110,max=950,color='#202024'){
 let r=lettering(value,{font,x,y,size,weight:Math.max(2,size*.027)});
 if(r.width>max)r=lettering(value,{font,x,y,size:size*max/r.width,weight:Math.max(2,size*.027)});
 return `<g aria-label="${escape(value)}">${toSVG(r,{color})}</g>`;
}
function text(value,x,y,size=54,{note=false,color='#202024'}={}){
 return `<text x="${x}" y="${y}" font-size="${size}" font-family="${note?'Reenie':'Sunrise'}" fill="${color}" opacity="${note?'.86':'.90'}" ${note?'':`stroke="${color}" stroke-width="1.05" paint-order="stroke fill" stroke-linejoin="round"`} filter="url(#graphite)">${value}</text>`;
}
function line(d,color='#CC0000',width=3){return `<g fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path d="${d}" stroke-width="${width}" opacity=".85"/><path d="${d}" transform="translate(.9 -.7)" stroke-width="${width*.65}" opacity=".24"/></g>`;}
const note=(value,x,y,size=51)=>text(value,x,y,size,{note:true,color:'#CC0000'});
// Verify the approved counts against the current repository documents.
const claude=read('../../../CLAUDE.md');
const decisions=read('../../../docs/decisoes.md');
const adrCount=[...decisions.matchAll(/^## ADR-\d{3} /gm)].length;
const skillSection=claude.split('## Skills (procedimentos)')[1].split('## Agentes')[0];
const skillCount=[...skillSection.matchAll(/^\| `[^`]+` \|/gm)].length;
if(adrCount!==11||skillCount!==12)throw Error(`Approved counts changed: ${adrCount} ADRs, ${skillCount} skills`);
for(const name of ['Maestro','Farol','Trilho','Bússola','Pena','Traço','Mural','Bolso']){
 if(!claude.includes(name))throw Error('Agent absent from current source: '+name);
}
// Sketch: title 200–430, support 490. Red spine x270. Six stops from y600
// to y1220. Data has three aligned counters; remaining stops have one key item.
let body=hand('A fundação',65,285,138,955)+hand('antes do código.',65,402,138,955,'#CC0000');
body+=line('M73 429 Q450 443 920 422','#CC0000',4);
body+=text('Do dado validado ao blog no ar.',70,492,52);
// Variable-pressure pencil spine; slight drift rather than a perfect vertical.
const center=[];
for(let i=0;i<=144;i++){const t=i/144;center.push([270+Math.sin(t*13)*1.4,570+t*650,.48+.32*Math.abs(2*t-1)]);}
const outline=getStroke(center,{size:8,thinning:.6,simulatePressure:false,streamline:0,smoothing:.4,last:true});
const polygon=outline.map((p,i)=>(i?'L':'M')+p.map(v=>v.toFixed(2)).join(',')).join(' ')+'Z';
body+=`<g fill="#CC0000" opacity=".87" filter="url(#graphite)"><path d="${polygon}"/><path d="${polygon}" opacity=".22" transform="translate(1 -.6)"/></g>`;
body+=line('M270 1219 Q267 1288 320 1291 L480 1291 M480 1291 L459 1278 M480 1291 L458 1305','#CC0000',6);
const stops=[['DADOS',600],['DECISÕES',740],['HARNESS',860],['AGENTES',980],['DESIGN',1100],['BLOG NO AR',1220]];
for(const [label,y]of stops){
 const d=`M${270-15} ${y-2} Q${270-17} ${y-17} 270 ${y-16} Q287 ${y-17} 287 ${y+1} Q285 ${y+17} 268 ${y+16} Q253 ${y+15} 255 ${y-2} Z`;
 body+=`<path d="${d}" fill="#F5EDE2"/>`+line(d,'#CC0000',4);
 body+=text(label,330,label==='DADOS'?557:label==='BLOG NO AR'?1208:y+15,54);
}
body+=hand('1.351',330,638,105,310)+hand('7',682,638,105,100)+hand('9',870,638,105,100);
body+=text('ônibus',350,682,44)+text('trem',686,682,44)+text('metrô',862,682,44);
body+=hand('11',712,780,130,160)+text('registradas',863,767,40);
body+=hand('12',712,900,130,160)+text('skills',886,888,46);
body+=hand('8',742,1020,130,130);
body+=hand('lápis',696,1130,88,320);
body+=text('como-usar-sp-blog.netlify.app',330,1262,52);
body+=note('premissa',65,578)+note('corrigida',65,625)
 +line('M169 643 Q229 656 253 623 M253 623 L234 632 M253 623 L253 644','#CC0000',3);
body+=note('em',91,937)+note('equipe',65,982)
 +line('M166 1000 Q220 1020 253 997 M253 997 L232 1001 M253 997 L244 1017','#CC0000',3);
body+=note('Dia 2',520,1310,72);
const html=`<!doctype html><meta charset="utf-8"><style>${css}</style><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">${defs}${header}${body}</svg><script>document.fonts.ready.then(()=>document.body.dataset.ready='yes')</script>`;
fs.mkdirSync(new URL('../../posts/04-dia-1-o-que-construimos/prints/',root),{recursive:true});
fs.writeFileSync(new URL('post04-hero.html',root),html);
console.log(`Generated post04-hero.html: ${adrCount} decisions, ${skillCount} skills, 8 named agents verified. Blog URL supplied and approved by owner.`);
