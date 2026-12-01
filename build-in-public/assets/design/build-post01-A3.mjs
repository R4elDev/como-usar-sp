// A3 is derived from the frozen A2 HTML. Do not regenerate or overwrite A2.
import fs from 'node:fs';
const root=new URL('.',import.meta.url);
let source=fs.readFileSync(new URL('post01-A2.html',root),'utf8');
function replaceOnce(before,after){
 if(source.split(before).length!==2)throw Error('Expected exactly one match: '+before.slice(0,90));
 source=source.replace(before,after);
}
replaceOnce('>decisao 011</text>','>decisão 011</text>');
// Synthetic pencil weight, applied before the same graphite grain filter.
const stronger=new Map([
 ['Validar o GTFS corrigiu minha primeira conclusão.',52],
 ['GTFS validado',54],['ônibus',54],['trem',54],['metrô',54],
]);
source=source.replace(/<text\b([^>]*)>([^<]*)<\/text>/g,(tag,attrs,text)=>{
 if(!stronger.has(text))return tag;
 attrs=attrs.replace(/font-size="[^"]+"/,`font-size="${stronger.get(text)}"`).replace('opacity=".86"','opacity=".90"');
 return `<text${attrs} stroke="#202024" stroke-width="1.05" stroke-linejoin="round" paint-order="stroke fill">${text}</text>`;
});
// Normalize the logo's cream paper towards white before multiply compositing.
// White multiplies as identity; a soft perimeter removes residual paper grain edges.
const logoDefs=`<filter id="logo-paper-white" color-interpolation-filters="sRGB"><feComponentTransfer>
 <feFuncR type="linear" slope="1.25" intercept="-.1"/>
 <feFuncG type="linear" slope="1.25" intercept="-.1"/>
 <feFuncB type="linear" slope="1.25" intercept="-.1"/>
 </feComponentTransfer></filter>
 <linearGradient id="logo-edge-x"><stop offset="0" stop-color="black"/><stop offset=".035" stop-color="white"/><stop offset=".965" stop-color="white"/><stop offset="1" stop-color="black"/></linearGradient>
 <linearGradient id="logo-edge-y" x2="0" y2="1"><stop offset="0" stop-color="black"/><stop offset=".035" stop-color="white"/><stop offset=".965" stop-color="white"/><stop offset="1" stop-color="black"/></linearGradient>
 <mask id="logo-mask-x" maskUnits="userSpaceOnUse" x="0" y="290" width="1254" height="650"><rect x="0" y="290" width="1254" height="650" fill="url(#logo-edge-x)"/></mask>
 <mask id="logo-mask-y" maskUnits="userSpaceOnUse" x="0" y="290" width="1254" height="650"><rect x="0" y="290" width="1254" height="650" fill="url(#logo-edge-y)"/></mask>`;
replaceOnce('<defs>','<defs>'+logoDefs);
replaceOnce('<svg x="798" y="42" width="212" height="135" viewBox="0 290 1254 650"><image',
 '<svg x="798" y="42" width="212" height="135" viewBox="0 290 1254 650" style="mix-blend-mode:multiply"><g mask="url(#logo-mask-x)"><g mask="url(#logo-mask-y)"><image filter="url(#logo-paper-white)"');
// The only raster image in the frozen A2 is the logo.
source=source.replace(/(<image filter="url\(#logo-paper-white\)"[^>]+\/>)(<\/svg>)/,'$1</g></g>$2');
fs.writeFileSync(new URL('post01-A3.html',root),source);
console.log('Generated post01-A3.html; A2 preserved. Verify TTF accent coverage with validate-lettering.mjs.');
