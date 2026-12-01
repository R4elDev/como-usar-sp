import fs from 'node:fs';
import {createFont,lettering,toSVG} from './lettering.mjs';
const font=createFont(fs.readFileSync(new URL('vendor/HersheySans1.svg',import.meta.url),'utf8'));
const result=lettering('Dia 1',{font,size:100,x:12,y:95});
// Ordered centerlines + per-segment widths and pressure, suitable for animation.
fs.writeFileSync(new URL('proposals/lettering-example.json',import.meta.url),JSON.stringify(result,null,2));
fs.writeFileSync(new URL('proposals/lettering-example.svg',import.meta.url),`<svg xmlns="http://www.w3.org/2000/svg" width="360" height="130"><rect width="360" height="130" fill="#F5EDE2"/>${toSVG(result,{filter:''})}</svg>`);
console.log(result.strokes.length+' ordered strokes; two passes per stroke');
