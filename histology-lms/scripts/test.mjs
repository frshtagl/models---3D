import assert from 'node:assert/strict';
import {questions,questionSets,concepts,maps,recall,slides,sources} from '../content.js';
import worker from '../dist/server/index.js';
const ids=new Set(sources.map(s=>s[0]));assert.equal(new Set(questions.map(q=>q[0])).size,questions.length);for(const q of questions){assert.equal(q[2].length,4);assert.ok(q[3]>=0&&q[3]<4);assert.ok(ids.has(q[5]));assert.ok(q[4]);assert.equal(q[6].length,4);q[6].forEach(r=>assert.ok(r.trim()))}for(const c of concepts)assert.ok(ids.has(c[3]));assert.ok(recall.length>=21);assert.ok(questions.length>=40);assert.equal(new Set(questions.map(q=>q[1])).size,questions.length);assert.ok(maps.length>=3);assert.equal(new Set(maps.map(m=>m.id)).size,maps.length);for(const m of maps){assert.ok(m.nodes.length>=5);assert.equal(new Set(m.nodes.map(n=>n[0])).size,m.nodes.length);for(const n of m.nodes)assert.ok(ids.has(n[3]))}
assert.equal(questionSets[0].questions.length,questions.length);const partition=questionSets.slice(1).flatMap(set=>set.questions.map(q=>q[0]));assert.equal(partition.length,questions.length);assert.equal(new Set(partition).size,questions.length);assert.ok(questions.every(q=>partition.includes(q[0])));
const req=(path,opts)=>new Request('http://127.0.0.1:8787'+path,opts);for(const path of ['/','/styles.css','/app.js','/content.js',...slides.map(s=>'/'+s.file)]){const r=await worker.fetch(req(path));assert.equal(r.status,200);assert.ok((await r.arrayBuffer()).byteLength>0)}
assert.deepEqual(await (await worker.fetch(req('/api/tutor/status'))).json(),{configured:false});
assert.equal((await worker.fetch(req('/api/tutor',{method:'POST',body:'{}'}))).status,503);
assert.equal((await worker.fetch(req('/api/tutor',{method:'POST',body:'{}'}),{GEMINI_API_KEY:'test-not-real'})).status,403);
assert.equal((await worker.fetch(req('/missing'))).status,404);
assert.equal((await worker.fetch(req('/.env'))).status,404);
let old=globalThis.fetch;globalThis.fetch=async(url,options)=>{assert.match(url,/generativelanguage.googleapis.com/);assert.equal(options.headers['x-goog-api-key'],'test-not-real');assert.equal(JSON.parse(options.body).contents[0].parts[0].text,'What is colloid?');return Response.json({candidates:[{content:{parts:[{text:'Mocked, not live provider response.'}]}}]})};
try{let res=await worker.fetch(req('/api/tutor',{method:'POST',headers:{Origin:'http://127.0.0.1:8787','Content-Type':'application/json'},body:JSON.stringify({question:'What is colloid?'})}),{GEMINI_API_KEY:'test-not-real'});assert.equal(res.status,200);assert.equal((await res.json()).answer,'Mocked, not live provider response.')}finally{globalThis.fetch=old}
console.log('PASS: content integrity, static assets, offline status, same-origin guard, secret path, mocked Gemini response.');
