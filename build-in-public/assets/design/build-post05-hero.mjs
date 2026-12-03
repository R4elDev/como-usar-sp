// Editorial comparison of planner estimates, not a screenshot or actual journey time.
import fs from 'node:fs';
import {createFont,lettering,toSVG} from './lettering.mjs';
const root=new URL('.',import.meta.url);
const read=path=>fs.readFileSync(new URL(path,root),'utf8');
const a3=read('post01-A3.html');
const css=a3.match(/<style>([\s\S]*?)<\/style>/)[1];
const defs=a3.match(/<defs>[\s\S]*?<\/defs>/)[0];
const oldHeader=a3.match(/<\/defs>([\s\S]*?)<g fill="#202024" filter="url\(#graphite\)">/)[1];
const logo=oldHeader.slice(oldHeader.indexOf('<svg x="798"'));
if(!logo.startsWith('<svg x="798"'))throw Error('Missing checked series logo');
const sans=createFont(read('vendor/HersheySans1.svg'));
const script=createFont(read('vendor/HersheyScript1.svg'));
const escape=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
function hand(value,x,y,size=138,max=955,color='#202024',font=sans){
 let r=lettering(value,{font,x,y,size,weight:Math.max(2,size*.027)});
 if(r.width>max)r=lettering(value,{font,x,y,size:size*max/r.width,weight:Math.max(2,size*.027)});
 return `<g aria-label="${escape(value)}">${toSVG(r,{color})}</g>`;
}
function text(value,x,y,size=54,{note=false,color='#202024'}={}){
 return `<text x="${x}" y="${y}" font-size="${size}" font-family="${note?'Reenie':'Sunrise'}" fill="${color}" opacity="${note?'.86':'.90'}" ${note?'':`stroke="${color}" stroke-width="1.05" paint-order="stroke fill" stroke-linejoin="round"`} filter="url(#graphite)">${value}</text>`;
}
function line(d,color='#CC0000',width=3){return `<g fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path d="${d}" stroke-width="${width}" opacity=".85"/><path d="${d}" transform="translate(.9 -.7)" stroke-width="${width*.65}" opacity=".24"/></g>`;}
// Fail if the documented comparison or its qualification changes.
const measurements=read('../../../docs/validacao-trajetos.md');
const row=measurements.split('\n').find(s=>s.includes('Mauá')&&s.includes('214 min'));
if(!row?.includes('139 min')||!row.includes('estimativa do planejador')||!measurements.includes('não foram conferidos em fonte independente'))throw Error('Recheck measured estimates and their limitations');
// Composition sketch: shared header 40–180; headline 200–430; route at 510;
// before 600–850, after 950–1195; connecting arrow on right; qualification at foot.
let body='<rect width="1080" height="1350" fill="#F5EDE2"/><rect width="1080" height="1350" filter="url(#paper)"/><rect width="1080" height="1350" fill="url(#vignette)"/>';
body+=hand('Dia 2',70,120,75,250,'#CC0000',script)+line('M70 140 Q150 148 250 136')+logo;
body+=hand('Dado oficial',65,285)+hand('também erra.',65,402,138,955,'#CC0000');
body+=line('M73 429 Q450 443 920 422','#CC0000',4);
body+=text('Mauá a Jundiaí',70,510,62);
body+=text('Antes: com desvio',135,600,54);
body+=hand('214',120,780,220,490)+text('min',585,780,70);
body+=text('ESTIMATIVA',135,850,54,{color:'#CC0000'});
body+=line('M730 760 Q780 780 780 830 L780 1050 Q780 1095 730 1095 M730 1095 L751 1082 M730 1095 L751 1108','#CC0000',4);
body+=text('modelo',812,913,54,{note:true,color:'#CC0000'})+text('revisto',812,962,54,{note:true,color:'#CC0000'});
body+=text('Depois',135,950,54);
body+=hand('139',120,1130,220,490,'#CC0000')+text('min',585,1130,70);
body+=text('ESTIMATIVA',135,1195,54,{color:'#CC0000'});
body+=text('COMPARAÇÃO EDITORIAL',90,1260,40);
body+=text('Sem conferência independente do tempo.',90,1310,47);
const html=`<!doctype html><meta charset="utf-8"><style>${css}</style><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">${defs}${body}</svg><script>document.fonts.ready.then(()=>document.body.dataset.ready='yes')</script>`;
fs.mkdirSync(new URL('../../posts/05-dia-2-dados-que-enganam/prints/',root),{recursive:true});
fs.writeFileSync(new URL('post05-hero.html',root),html);
console.log('Generated post05-hero.html; both planner outputs explicitly marked ESTIMATIVA.');
