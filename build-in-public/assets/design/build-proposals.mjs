import fs from 'node:fs';
import {createFont,lettering,toSVG} from './lettering.mjs';
const here=new URL('.',import.meta.url),read=p=>fs.readFileSync(new URL(p,here),'utf8'),write=(p,s)=>fs.writeFileSync(new URL(p,here),s);
const sans=createFont(read('vendor/HersheySans1.svg')),script=createFont(read('vendor/HersheyScript1.svg'));
const faces=[['Reenie','ReenieBeanie.ttf'],['Rainbow','OvertheRainbow.ttf'],['Sunrise','WaitingfortheSunrise.ttf'],['Shadows','ShadowsIntoLight.ttf']];
const css=faces.map(([family,file])=>`@font-face{font-family:${family};src:url(data:font/ttf;base64,${fs.readFileSync(new URL('../fonts/'+file,here)).toString('base64')})}`).join('');
const defs=`<defs>
<filter id="graphite" x="-4%" y="-12%" width="108%" height="124%" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceGraphic" stdDeviation=".8" result="blur"/>
<feComponentTransfer in="blur" result="halo"><feFuncA type="linear" slope=".12"/></feComponentTransfer>
<feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="3" seed="19" result="grain"/>
<feColorMatrix in="grain" type="matrix" values="0 0 0 0 .1 0 0 0 0 .1 0 0 0 0 .1 0 0 0 1.4 .25" result="relief"/>
<feComposite in="SourceGraphic" in2="relief" operator="in" result="pencil"/>
<feBlend in="pencil" in2="grain" mode="multiply" result="multiplied"/>
<feComposite in="multiplied" in2="pencil" operator="in" result="ink"/>
<feMerge><feMergeNode in="halo"/><feMergeNode in="ink"/></feMerge>
</filter>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".6" numOctaves="3" seed="7"/><feColorMatrix values="0 0 0 0 .4 0 0 0 0 .32 0 0 0 0 .2 0 0 0 .075 0"/></filter>
<radialGradient id="vignette"><stop offset="65%" stop-color="#F5EDE2" stop-opacity="0"/><stop offset="100%" stop-color="#907d61" stop-opacity=".07"/></radialGradient>
</defs>`;
const paper=(w,h)=>`<rect width="${w}" height="${h}" fill="#F5EDE2"/><rect width="${w}" height="${h}" filter="url(#paper)"/><rect width="${w}" height="${h}" fill="url(#vignette)"/>`;
const txt=(text,x,y,size=48,family='Sunrise',color='#202024')=>`<text x="${x}" y="${y}" font-size="${size}" font-family="${family}" fill="${color}" opacity=".86" filter="url(#graphite)">${text}</text>`;
function hand(text,x,y,size=110,max=940,color='#202024',font=sans){let r=lettering(text,{font,size,x,y,weight:Math.max(2,size*.027)});if(r.width>max)r=lettering(text,{font,size:size*max/r.width,x,y,weight:Math.max(2,size*.027)});return toSVG(r,{color});}
const stroke=(d,color='#CC0000',w=3)=>`<g fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round" filter="url(#graphite)"><path opacity=".85" stroke-width="${w}" d="${d}"/><path opacity=".24" transform="translate(.8 -.7)" stroke-width="${w*.6}" d="${d}"/></g>`;
const html=(svg,w,h)=>`<!doctype html><meta charset="utf-8"><style>${css}html,body{margin:0;width:${w}px;height:${h}px;overflow:hidden}svg{display:block}</style>${svg}<script>document.fonts.ready.then(()=>document.body.dataset.ready='yes')</script>`;
// Sketch: header 0–170; title 205–385; annotated premise 475–635;
// evidence 770–940; decision 1080–1205. Wide breathing spaces between.
let p=defs+paper(1080,1350);
p+=hand('Dia 1',70,120,75,250,'#CC0000',script)+stroke('M70 140 Q150 148 250 136');
const logo=fs.readFileSync(new URL('../logo.png',here)).toString('base64');
p+=`<svg x="798" y="42" width="212" height="135" viewBox="0 290 1254 650"><image width="1254" height="1254" href="data:image/png;base64,${logo}"/></svg>`;
p+=hand('Validei os dados.',65,285,138,955)+hand('Mudei o plano.',65,402,138,955,'#CC0000');
p+=stroke('M73 429 Q450 443 920 422','#CC0000',4);
p+=txt('Validar o GTFS corrigiu minha primeira conclusão.',70,492,43);
p+=txt('premissa errada',735,567,49,'Reenie','#CC0000')+stroke('M765 579 Q717 602 676 617 M676 617 L694 599 M676 617 L701 620');
p+=txt('Sem dado de metrô e trem',90,627,57)+txt('(paráfrase da premissa inicial)',90,675,40,'Reenie');
p+=stroke('M84 608 Q385 621 658 607','#CC0000',3.4);
p+=stroke('M78 709 Q530 714 995 704','#202024',1.7);
p+=txt('GTFS validado',90,779,54)+txt('dado real',797,752,54,'Reenie','#CC0000')+stroke('M827 766 Q812 797 782 809 M782 809 L789 790 M782 809 L804 807');
p+=hand('1.351',80,938,174,370)+hand('7',532,938,174,140,'#CC0000')+hand('9',817,938,174,140,'#CC0000');
p+=txt('ônibus',126,1004,52)+txt('trem',543,1004,52)+txt('metrô',819,1004,52);
p+=stroke('M251 1036 Q385 1081 558 1087 M583 1037 L575 1086 M867 1034 Q750 1087 575 1087 M575 1087 L560 1073 M575 1087 L588 1070','#CC0000',3.4);
p+=txt('decisao 011',744,1138,55,'Reenie','#CC0000')+stroke('M746 1149 Q715 1172 683 1183 M683 1183 L702 1181 M683 1183 L691 1165');
p+=hand('GTFS: base única',82,1230,92,900);
write('post01-A2.html',html(`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">${p}</svg>`,1080,1350));
// Six 1080px-wide panels. Export each at 360px as well as the comparative sheet.
const labels=['A · TRACO / Hershey Sans + perfect-freehand','B1 · Reenie Beanie','B2 · Over the Rainbow','B3 · Waiting for the Sunrise','B4 · Shadows Into Light','C · recomendação / Hershey + Sunrise + Reenie'];
function panel(i){let s=paper(1080,650)+txt(labels[i],50,60,28,'Sunrise');
 if(i===0||i===5){s+=hand('Validei os dados.',48,202,125,980)+hand('Mudei o plano.',48,315,125,980,'#CC0000');s+=txt('Validar o GTFS corrigiu minha primeira conclusão.',50,409,43,i===0?'Reenie':'Sunrise');s+=hand('1.351',50,604,150,500);if(i===5)s+=txt('dado real',600,580,62,'Reenie','#CC0000');}
 else{const f=faces[i-1][0];s+=txt('Validei os dados.',50,202,108,f)+txt('Mudei o plano.',50,315,108,f,'#CC0000')+txt('Validar o GTFS corrigiu minha primeira conclusão.',50,409,43,f)+txt('1.351',50,604,150,f);}
 return s;}
let sheet=defs;
for(let i=0;i<6;i++){const content=panel(i);write(`specimen-${i}.html`,html(`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="650">${defs}${content}</svg>`,1080,650));sheet+=`<g transform="translate(${i%3*1080} ${Math.floor(i/3)*650})">${content}</g>`;}
write('tipografia.html',html(`<svg xmlns="http://www.w3.org/2000/svg" width="3240" height="1300">${sheet}</svg>`,3240,1300));
console.log('Generated static HTML sources. All font data embedded; no browser network requests.');
