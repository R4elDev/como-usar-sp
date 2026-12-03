import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createFont,lettering} from './lettering.mjs';
const font=createFont(fs.readFileSync(new URL('vendor/HersheySans1.svg',import.meta.url),'utf8'));
const notice=fs.readFileSync(new URL('vendor/NOTICE-hershey.txt',import.meta.url),'utf8');
const moduleSource=fs.readFileSync(new URL('lettering.mjs',import.meta.url),'utf8');
for(const name of ['HersheySans1.svg','HersheyScript1.svg']){
 const xml=fs.readFileSync(new URL('vendor/'+name,import.meta.url),'utf8');
 const metadata=xml.match(/<metadata>([\s\S]*?)<\/metadata>/)[1];
 const literal=metadata.slice(metadata.indexOf('The Hershey Fonts are')).trim();
 assert(notice.includes(literal)&&moduleSource.includes(literal),'Preserve exact license text: '+name);
}
const opts={font,size:120,x:30,y:150};
const a=lettering('A 1.351 metrô decisão única',opts);
assert.deepEqual(a,lettering(a.text,opts),'seed must reproduce exact output');
assert.equal(a.strokes.filter(s=>s.char==='A').length,3,'A must retain three pen lifts');
for(const [i,s]of a.strokes.entries()){
 assert.equal(s.order,i);
 assert.equal(s.passes.length,2);
 assert(s.points.every(p=>p.every(Number.isFinite)));
 if(s.points.length>5){assert(s.points[0][2]>s.points[Math.floor(s.points.length/2)][2]);assert(s.points.at(-1)[2]>.8);}
 for(const seg of s.segments){assert(seg.widthStart>0&&seg.widthEnd>0);}
}
assert.throws(()=>lettering('🚇',opts),/Missing glyph/);
const cubic=createFont('<glyph unicode="x" horiz-adv-x="1000" d="M0 0 C100 300 400 300 500 0 M600 0 L700 100"/>');
const curved=lettering('x',{font:cubic});
assert.equal(curved.strokes.length,2);
assert(curved.strokes[0].points.length>24);
// Guard actual Portuguese captions against stripped or substituted accents.
// Also exercise words not currently present in the poster, for future captions.
// "é"/"e" and "nó"/"no" are valid word pairs. Exact caption comparisons
// below enforce their contextual spelling without rejecting a valid contraction.
const required=['Mauá','Jundiaí','também','comparação','decisão','decisões','fundação','lápis','não','até','ônibus','metrô','única','paráfrase','conclusão','código','instruções','informação','Bússola','conferência','verificações'];
const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
function assertPortugueseAccents(text){
 const lookup=new Map(required.map(word=>[fold(word),word]));
 for(const word of text.normalize('NFC').match(/\p{L}+/gu)||[]){
  const expected=lookup.get(fold(word));
  if(expected)assert.equal(word.toLowerCase(),expected.toLowerCase(),'Missing/wrong Portuguese accent: '+word);
 }
}
for(const word of required){assertPortugueseAccents(word);assert.throws(()=>assertPortugueseAccents(fold(word)),/Portuguese accent/);}
const seriesCaptions={
 'post02-hero.html':['Antes do código,','as instruções.','CLAUDE.md','passos + verificações','Skill é procedimento.','10 skills','delegar','nó do grafo','decisão','avaliar','curar dados','relatar','tarifas','publicar','GTFS','fechar o dia','contexto','como agir'],
 'post03-hero.html':['Delegar pesquisa.','Conferir os fatos.','Maestro','fonte independente','Pesquisa pede conferência.','Farol','pesquisa','Trilho','pesquisa','Bússola','pesquisa','Pena','relata','conferir','tarifas bateram'],
 'post04-hero.html':['A fundação','antes do código.','1.351','7','9','11','12','8','lápis','Do dado validado ao blog no ar.','DADOS','DECISÕES','HARNESS','AGENTES','DESIGN','BLOG NO AR','ônibus','trem','metrô','registradas','skills','como-usar-sp-blog.netlify.app','premissa','corrigida','em','equipe','Dia 2'],
 'post05-hero.html':['Dia 2','Dado oficial','também erra.','214','139','Mauá a Jundiaí','Antes: com desvio','min','ESTIMATIVA','modelo','revisto','Depois','min','ESTIMATIVA','COMPARAÇÃO EDITORIAL','Sem conferência independente do tempo.'],
};
for(const [filename,expected]of Object.entries(seriesCaptions)){
 const url=new URL(filename,import.meta.url);
 if(!fs.existsSync(url))continue;
 const markup=fs.readFileSync(url,'utf8');
 const headings=[...markup.matchAll(/aria-label="([^"]+)"/g)].map(m=>m[1]);
 const captions=[...markup.matchAll(/<text\b[^>]*>([^<]*)<\/text>/g)].map(m=>m[1]);
 assert.deepEqual([...headings,...captions],expected,'Reviewed Portuguese copy: '+filename);
 [...headings,...captions].forEach(assertPortugueseAccents);
 if(filename==='post05-hero.html'){
  assert.equal(captions.filter(s=>s==='ESTIMATIVA').length,2,'Both estimates must carry their own label');
  assert(captions.includes('Sem conferência independente do tempo.'),'Keep the uncertainty visible');
 }
}
const a3URL=new URL('post01-A3.html',import.meta.url);
if(fs.existsSync(a3URL)){
 const poster=fs.readFileSync(a3URL,'utf8');
 const captions=[...poster.matchAll(/<text\b[^>]*>([^<]*)<\/text>/g)].map(m=>m[1]);
 const expected=[
  'Validar o GTFS corrigiu minha primeira conclusão.','premissa errada',
  'Sem dado de metrô e trem','(paráfrase da premissa inicial)',
  'GTFS validado','dado real','ônibus','trem','metrô','decisão 011',
 ];
 assert.deepEqual(captions,expected,'Poster captions must match the reviewed Portuguese copy word for word');
 captions.forEach(assertPortugueseAccents);
}
// Read the TrueType cmap to ensure accents are real glyphs, with no font fallback.
function glyphID(buffer,codePoint){
 const u16=p=>buffer.readUInt16BE(p),u32=p=>buffer.readUInt32BE(p);
 let cmap;
 for(let i=0;i<u16(4);i++){const p=12+i*16;if(buffer.toString('ascii',p,p+4)==='cmap')cmap=u32(p+8);}
 assert(cmap!==undefined,'Font needs cmap');
 for(let i=0;i<u16(cmap+2);i++){
  const record=cmap+4+i*8,platform=u16(record),encoding=u16(record+2);
  if(platform!==0&&!(platform===3&&(encoding===1||encoding===10)))continue;
  const table=cmap+u32(record+4),format=u16(table);
  if(format===12){for(let j=0;j<u32(table+12);j++){const p=table+16+j*12,start=u32(p),end=u32(p+4);if(codePoint>=start&&codePoint<=end)return u32(p+8)+codePoint-start;}}
  if(format===4&&codePoint<=0xffff){
   const count=u16(table+6)/2,end=table+14,start=end+count*2+2,delta=start+count*2,range=delta+count*2;
   for(let j=0;j<count;j++){if(codePoint<u16(start+j*2)||codePoint>u16(end+j*2))continue;
    const offset=u16(range+j*2),adjust=u16(delta+j*2);
    if(!offset)return(codePoint+adjust)&0xffff;
    const g=u16(range+j*2+offset+(codePoint-u16(start+j*2))*2);return g?(g+adjust)&0xffff:0;
   }
  }
 }
 return 0;
}
for(const filename of ['ReenieBeanie.ttf','WaitingfortheSunrise.ttf']){
 const fontBuffer=fs.readFileSync(new URL('../fonts/'+filename,import.meta.url));
 for(const char of 'ãçõéôáúí')assert(glyphID(fontBuffer,char.codePointAt(0))>0,filename+' must have '+char);
}
console.log('Portuguese accent guard passed, including negative cases, A3 captions and real TTF coverage: ã ç õ é ô á ú.');
console.log('Validated deterministic output, ordered pen lifts, pressure, segment widths, accents, cubic sampling and missing glyph errors.');
