import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root=new URL('../../',import.meta.url);
const hash=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const posts=['01-dia-1-problema-e-escolhas','02-antes-de-codar-escopo-em-skills','03-meu-time-de-agentes'];
const sources=['post01-A3','post02-hero','post03-hero'];
const frozen=new Map([
 ['assets/design/proposals/post01-A2.png','52c7b29db9444ed288bc77fc6a3e22955e60be5c2b6c8df177824301d797b5a8'],
 ['assets/design/post01-A2.html','aa42c6405b77b44498ac41e4e0e44782b1602a8713483cd69300b31b636df287'],
 ['assets/design/proposals/post01-A2-360.png','142a8d793fe2f7826508daf3b520834ebeb148766e9234b334da85638073c9be'],
]);
for(const post of posts)for(const name of ['capa.png','print.png']){
 const path=`posts/${post}/prints/${name}`;
 if(fs.existsSync(new URL(path,root)))frozen.set(path,hash(new URL(path,root)));
}
for(let i=0;i<posts.length;i++)for(const small of [false,true]){
 const source=new URL(`assets/design/proposals/${sources[i]}${small?'-360':''}.png`,root);
 const bytes=fs.readFileSync(source);
 assert.equal(bytes.subarray(1,4).toString(),'PNG');
 assert.equal(bytes.readUInt32BE(16),small?360:1080);
 assert.equal(bytes.readUInt32BE(20),small?450:1350);
 const destination=new URL(`posts/${posts[i]}/prints/hero${small?'-360':''}.png`,root);
 fs.copyFileSync(source,destination);
 assert.equal(hash(source),hash(destination));
 console.log(`Finalized posts/${posts[i]}/prints/hero${small?'-360':''}.png`);
}
for(const [path,expected]of frozen)assert.equal(hash(new URL(path,root)),expected,'Preserve '+path);
console.log('PNG dimensions and exact copies verified; A2 and all existing capa/print files preserved.');
