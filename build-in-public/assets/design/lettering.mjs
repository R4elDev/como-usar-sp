/*
HersheySans1.svg e HersheyScript1.svg: avisos dos dados SVG abaixo.
LICENSE-hersheytext.txt (MIT) aplica-se somente ao CODIGO do pacote hersheytext 2.0.0.
Os SVGs nao sao descritos aqui como MIT nem como dominio publico.

Font name: Hershey Sans 1-stroke

Originally prepared in 2011 and converted to SVG fonts
in 2019 by Windell H. Oskay, www.evilmadscientist.com

Contents adapted from emergent.unpythonic.net/software/hershey
 by way of "Hershey Fonts in SVG" by Marty McGuire
 http://www.thingiverse.com/thing:6168
 
-------------------------------------------------------------------
The Hershey Fonts are a set of vector fonts with a liberal license.

USE RESTRICTION:
    This distribution of the Hershey Fonts may be used by anyone for
    any purpose, commercial or otherwise, providing that:
        1. The following acknowledgements must be distributed with
            the font data:
            - The Hershey Fonts were originally created by Dr.
                A. V. Hershey while working at the U. S.
                National Bureau of Standards.
            - The format of the Font data in this distribution
                was originally created by
                    James Hurt
                    Cognition, Inc.
                    900 Technology Park Drive
                    Billerica, MA 01821
                    (mit-eddie!ci-dandelion!hurt)
        2. The font data in this distribution may be converted into
            any other format *EXCEPT* the format distributed by
            the U.S. NTIS where each point is described
            in eight bytes as "xxx yyy:", where xxx and yyy are
            the coordinate values as ASCII numbers.

*/
// Hershey data acknowledgements and use restriction: see literal notice below.
// Code authored for Como Usar SP; perfect-freehand 1.2.2 is MIT (vendor license).
import { getStroke } from './vendor/perfect-freehand.mjs';

const decode = s => s.replace(/&#x([\da-f]+);/gi,(_,n)=>String.fromCodePoint(parseInt(n,16))).replace(/&#(\d+);/g,(_,n)=>String.fromCodePoint(+n)).replace(/&quot;/g,'"').replace(/&apos;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
/** Parse vendored absolute M/L/C paths; sample cubic curves in original order. */
export function createFont(xml) {
  const glyphs = new Map();
  for (const match of xml.matchAll(/<glyph\s+([^>]+)\/>/g)) {
    const a=Object.fromEntries([...match[1].matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],decode(m[2])]));
    if (!a.unicode) continue;
    const d=a.d||'';
    if (d.replace(/[MLC]/g,'').match(/[A-Za-z]/)) {glyphs.set(a.unicode,{unsupported:true});continue;}
    const strokes=[];
    for(const command of d.matchAll(/([MLC])([^MLC]*)/g)){
      const nums=command[2].match(/-?\d*\.?\d+(?:e[-+]?\d+)?/gi)?.map(Number)||[];
      if(command[1]==='M'){strokes.push([[nums[0],nums[1]]]);}
      else if(command[1]==='L'){for(let i=0;i<nums.length;i+=2)strokes.at(-1).push([nums[i],nums[i+1]]);}
      else {for(let i=0;i<nums.length;i+=6){const p=strokes.at(-1).at(-1);for(let j=1;j<=24;j++){const t=j/24,u=1-t;strokes.at(-1).push([u*u*u*p[0]+3*u*u*t*nums[i]+3*u*t*t*nums[i+2]+t*t*t*nums[i+4],u*u*u*p[1]+3*u*u*t*nums[i+1]+3*u*t*t*nums[i+3]+t*t*t*nums[i+5]]);}}}
    }
    glyphs.set(a.unicode,{advance:+a['horiz-adv-x']||378,strokes});
  }
  return {glyphs};
}
const fmt=n=>+n.toFixed(2);
const line=pts=>pts.map((p,i)=>(i?'L':'M')+fmt(p[0])+','+fmt(p[1])).join(' ');
const outline=pts=>pts.length?line(pts)+'Z':'';
/** Source glyph M order is preserved; this is plotting order, not a claim about human ductus.
 * strokes[].points = [x,y,pressure]; segments carry endpoint widths in SVG pixels.
 * Each stroke has two ordered passes; animate its centerline as a mask over outlineD.
 * size is the nominal em; cap height in these fonts is 0.662 * size.
 */
export function lettering(text,{font,size=100,x=0,y=0,seed=71,weight=2.5,spacing=0}={}) {
  if(!font)throw Error('Pass createFont(svgSource) as font');
  let state=seed>>>0,pen=x,index=0;
  const random=()=>((state=(1664525*state+1013904223)>>>0)/4294967296);
  const strokes=[];
  for(const [charIndex,char]of [...text].entries()){
    const glyph=font.glyphs.get(char);
    if(!glyph)throw Error('Missing glyph: '+char);
    if(glyph.unsupported)throw Error('Unsupported SVG commands in glyph: '+char);
    const scale=size/1000,dy=(random()-.5)*size*.017,slant=(random()-.5)*.04;
    for(const [glyphStrokeIndex,raw]of glyph.strokes.entries()){
      let points=[];
      const mapped=raw.map(([a,b])=>[pen+(a+b*slant)*scale,y-b*scale+dy]);
      for(let i=0;i<mapped.length-1;i++){
        const a=mapped[i],b=mapped[i+1],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/2));
        for(let j=0;j<n;j++){let t=j/n;points.push([a[0]+(b[0]-a[0])*t+(random()-.5)*.45,a[1]+(b[1]-a[1])*t+(random()-.5)*.45]);}
      }
      if(!mapped.length)continue;
      points.push(mapped.at(-1));
      // Slight overrun, kept in stroke order.
      if(points.length>1){const a=points.at(-2),b=points.at(-1),d=Math.hypot(b[0]-a[0],b[1]-a[1])||1;points.push([b[0]+(b[0]-a[0])/d*.65,b[1]+(b[1]-a[1])/d*.65]);}
      points=points.map((p,i)=>[...p,.4+.48*Math.pow(Math.abs(2*i/Math.max(1,points.length-1)-1),1.6)]);
      const width=p=>weight*2*(1-.65+1.3*p[2]);
      const segments=points.slice(1).map((p,i)=>({from:points[i].slice(0,2),to:p.slice(0,2),widthStart:width(points[i]),widthEnd:width(p)}));
      const passes=[0,1].map(pass=>{const pts=points.map(p=>[p[0]+(pass?.6:0),p[1]+(pass?-.35:0),p[2]]);return {pass,centerlineD:line(pts),outlineD:outline(getStroke(pts,{size:weight*2,thinning:.65,simulatePressure:false,smoothing:.35,streamline:0,last:true})),opacity:pass?.22:.86};});
      strokes.push({order:index++,charIndex,char,glyphStrokeIndex,points,segments,passes});
    }
    pen+=glyph.advance*scale+spacing;
  }
  return {text,width:pen-x,strokes};
}
export function toSVG(result,{color='#202024',filter='graphite'}={}){
  return `<g fill="${color}"${filter?` filter="url(#${filter})"`:''}>`+result.strokes.map(s=>`<g data-order="${s.order}" data-char-index="${s.charIndex}" data-glyph-stroke="${s.glyphStrokeIndex}">`+s.passes.map(p=>`<path data-pass="${p.pass}" opacity="${p.opacity}" d="${p.outlineD}"/>`).join('')+'</g>').join('')+'</g>';
}
