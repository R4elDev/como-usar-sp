// Approved combination C; reuse the checked A3 paper, graphite, logo and day tag.
import fs from 'node:fs';
import {createFont,lettering,toSVG} from './lettering.mjs';
const root=new URL('.',import.meta.url);
const a3=fs.readFileSync(new URL('post01-A3.html',root),'utf8');
const style=a3.match(/<style>([\s\S]*?)<\/style>/)[1];
const defs=a3.match(/<defs>[\s\S]*?<\/defs>/)[0];
const header=a3.match(/<\/defs>([\s\S]*?)<g fill="#202024" filter="url\(#graphite\)">/)[1];
const font=createFont(fs.readFileSync(new URL('vendor/HersheySans1.svg',root),'utf8'));
const escape=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
function hand(text,x,y,size=110,max=950,color='#202024'){
 let result=lettering(text,{font,x,y,size,weight:Math.max(2,size*.027)});
 if(result.width>max)result=lettering(text,{font,x,y,size:size*max/result.width,weight:Math.max(2,size*.027)});
 return `<g aria-label="${escape(text)}">${toSVG(result,{color})}</g>`;
}
function text(value,x,y,size=54,{family='Sunrise',color='#202024',strong=true,anchor='start'}={}){
 return `<text x="${x}" y="${y}" font-size="${size}" font-family="${family}" text-anchor="${anchor}" fill="${color}" opacity="${strong?'.90':'.86'}" ${strong?'stroke="'+color+'" stroke-width="1.05" paint-order="stroke fill" stroke-linejoin="round"':''} filter="url(#graphite)">${value}</text>`;
}
const note=(value,x,y,size=55)=>text(value,x,y,size,{family:'Reenie',color:'#CC0000',strong:false});
function line(d,color='#202024',width=3){return `<g fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path d="${d}" stroke-width="${width}" opacity=".85"/><path d="${d}" transform="translate(.9 -.7)" stroke-width="${width*.65}" opacity=".24"/></g>`;}
const arrow=(d,tip,color='#202024',width=3)=>line(d+' '+tip,color,width);
function page(body){return `<!doctype html><meta charset="utf-8"><style>${style}</style><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">${defs}${header}${body}</svg><script>document.fonts.ready.then(()=>document.body.dataset.ready='yes')</script>`;}
const title=(a,b)=>hand(a,65,285,138,955)+hand(b,65,402,138,955,'#CC0000')+line('M73 429 Q450 443 920 422','#CC0000',4);
// POST 02 sketch: heading 200–490; ten procedure labels in two fans 630–1140;
// CLAUDE.md in the center, below which the outcome is steps + checks.
let p2=title('Antes do código,','as instruções.');
p2+=text('Skill é procedimento.',70,492,58);
p2+=note('10 skills',85,565)+arrow('M200 580 Q255 591 301 622','M301 622 L280 615 M301 622 L291 601','#CC0000');
const left=['delegar','decisão','curar dados','tarifas','GTFS'];
const right=['nó do grafo','avaliar','relatar','publicar','fechar o dia'];
for(let i=0;i<5;i++){
 const y=650+i*120;
 p2+=line(`M350 870 Q312 ${830+(y-650)*.12} 294 ${y-20}`,'#202024',2.6);
 p2+=line(`M733 870 Q768 ${830+(y-650)*.12} 788 ${y-20}`,'#202024',2.6);
 p2+=text(left[i],78,y,53)+text(right[i],800,y,53);
}
p2+=line('M347 814 Q540 806 733 816 L735 937 Q540 944 348 935 Z','#202024',3.3);
p2+=hand('CLAUDE.md',358,880,76,361);
p2+=text('contexto',539,922,42,{anchor:'middle'});
// "Como agir" describes the procedure branches on both sides, not CLAUDE.md.
p2+=note('como agir',408,1080,58)
 +arrow('M430 1058 Q370 1008 306 1013','M306 1013 L328 1002 M306 1013 L328 1024','#CC0000',3)
 +arrow('M586 1058 Q685 1044 775 1013','M775 1013 L754 1006 M775 1013 L761 1031','#CC0000',3);
p2+=hand('passos + verificações',145,1255,84,840);
p2+=line('M150 1280 Q530 1288 945 1277','#CC0000',3);
fs.writeFileSync(new URL('post02-hero.html',root),page(p2));
// POST 03 sketch: title; four agents around the coordinator; a red return
// arrow makes the check visible. The bottom note cites the tariff comparison.
let p3=title('Delegar pesquisa.','Conferir os fatos.');
p3+=text('Pesquisa pede conferência.',70,492,56);
// Black arrows = delegation for the research agents, report to Maestro for Pena.
p3+=arrow('M414 790 Q340 720 270 672','M270 672 L292 679 M270 672 L281 694','#202024',3);
p3+=arrow('M668 790 Q730 727 797 673','M797 673 L776 679 M797 673 L787 694','#202024',3);
p3+=arrow('M414 900 Q336 949 273 974','M273 974 L296 976 M273 974 L287 956','#202024',3);
p3+=arrow('M810 978 Q745 940 680 902','M680 902 L691 922 M680 902 L702 904','#202024',3);
p3+=line('M358 790 Q530 777 721 792 L724 909 Q540 918 356 906 Z','#202024',3.3);
p3+=hand('Maestro',378,871,101,320);
p3+=text('Farol',95,650,66)+text('pesquisa',95,704,45);
p3+=text('Trilho',800,650,66)+text('pesquisa',800,704,45);
p3+=text('Bússola',95,1007,66)+text('pesquisa',95,1061,45);
p3+=text('Pena',820,1007,66)+text('relata',820,1061,45);
// All three researchers return to a shared junction above Maestro; the final
// arrow enters Maestro, who checks their research. Pena remains a separate role.
p3+=line('M250 710 Q380 731 540 740','#CC0000',3.5);
p3+=line('M800 710 Q680 732 540 740','#CC0000',3.5);
p3+=line('M265 965 Q300 949 307 920 L307 768 Q307 738 540 740','#CC0000',3.5);
p3+=arrow('M540 740 Q538 763 540 784','M540 784 L528 765 M540 784 L552 765','#CC0000',3.5);
p3+=note('conferir',442,699,59);
p3+=note('tarifas bateram',680,1152,57)+arrow('M783 1169 Q744 1200 686 1210','M686 1210 L708 1214 M686 1210 L701 1192','#CC0000',3.4);
p3+=hand('fonte independente',148,1260,87,840);
p3+=line('M153 1280 Q530 1289 940 1278','#CC0000',3);
fs.writeFileSync(new URL('post03-hero.html',root),page(p3));
console.log('Generated post02-hero.html and post03-hero.html using only reviewed source facts.');
