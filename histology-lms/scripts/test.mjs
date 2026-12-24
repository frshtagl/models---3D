import assert from 'node:assert/strict';
import {questions,questionSets,concepts,maps,recall,slides,slideComparisons,sources,listeningLessons,practicalStations,courseUnits} from '../content.js';
import {recordAttempt,toggleBookmark,reviewBank,summarize} from '../progress.js';
import worker from '../dist/server/index.js';
const ids=new Set(sources.map(s=>s[0]));assert.equal(courseUnits.length,5);assert.equal(new Set(courseUnits.map(u=>u.id)).size,courseUnits.length);for(const u of courseUnits){assert.equal(u.objectives.length,3);assert.equal(u.sections.length,4);assert.equal(u.check.length,2);u.sections.forEach(c=>assert.ok(c[0]&&c[1].length>100));u.sources.forEach(id=>assert.ok(ids.has(id)));u.links.forEach(([,href])=>assert.match(href,/^#(slide|mind(?:\/[a-z-]+)?|quiz|recall|listen)$/))};assert.equal(new Set(questions.map(q=>q[0])).size,questions.length);for(const q of questions){assert.equal(q[2].length,4);assert.ok(q[3]>=0&&q[3]<4);assert.ok(ids.has(q[5]));assert.ok(q[4]);assert.equal(q[6].length,4);q[6].forEach(r=>assert.ok(r.trim()))}for(const c of concepts)assert.ok(ids.has(c[3]));assert.ok(recall.length>=21);assert.ok(questions.length>=40);assert.equal(new Set(questions.map(q=>q[1])).size,questions.length);assert.ok(maps.length>=4);assert.equal(new Set(maps.map(m=>m.id)).size,maps.length);for(const m of maps){assert.ok(m.nodes.length>=5);assert.equal(new Set(m.nodes.map(n=>n[0])).size,m.nodes.length);for(const n of m.nodes)assert.ok(ids.has(n[3]))}
const spatial=maps.find(m=>m.id==='polarity-section');assert.ok(spatial.spatial);assert.equal(spatial.nodes.length,7);for(const n of spatial.nodes){assert.equal(n[4].length,2);assert.ok(n[4][0]>0&&n[4][0]<330&&n[4][1]>0&&n[4][1]<354)};
assert.equal(questionSets[0].questions.length,questions.length);const partition=questionSets.slice(1).flatMap(set=>set.questions.map(q=>q[0]));assert.equal(partition.length,questions.length);assert.equal(new Set(partition).size,questions.length);assert.ok(questions.every(q=>partition.includes(q[0])));
assert.equal(new Set(slideComparisons.map(c=>c.id)).size,slideComparisons.length);assert.equal(slideComparisons.length,9);assert.equal(slideComparisons.filter(c=>c.group==='Normal comparisons').length,2);for(const c of slideComparisons){assert.ok(ids.has(c.id));assert.match(sources.find(s=>s[0]===c.id)[2],/^https:\/\/webpath\.med\.utah\.edu\/ENDOHTML\//);assert.ok(c.task.length>40)}
assert.equal(listeningLessons.length,6);assert.equal(new Set(listeningLessons.map(l=>l.id)).size,6);for(const l of listeningLessons){assert.equal(l.parts.length,3);l.parts.forEach(p=>assert.ok(p[0]&&p[1].length>80));l.sources.forEach(id=>assert.ok(ids.has(id)))}
assert.ok(questions.length>=46);assert.equal(practicalStations.length,6);assert.equal(new Set(practicalStations.map(s=>s.id)).size,6);for(const s of practicalStations){assert.equal(s.prompts.length,3);assert.equal(s.rubric.length,3);assert.ok(ids.has(s.source));if(s.slide)assert.ok(slides.some(im=>im.id===s.slide))}
const p={};const sample=questions.slice(0,3);assert.deepEqual(summarize(sample,p),{total:3,attempted:0,latestCorrect:0,missed:0,bookmarked:0,review:0});recordAttempt(p,sample[0][0],false,10);recordAttempt(p,sample[1][0],true,11);toggleBookmark(p,sample[0][0]);toggleBookmark(p,sample[2][0]);assert.equal(reviewBank(sample,p).length,2);assert.equal(reviewBank(sample,p,'missed').length,1);assert.equal(reviewBank(sample,p,'bookmarked').length,2);recordAttempt(p,sample[0][0],true,12);assert.equal(reviewBank(sample,p,'missed').length,0);assert.equal(reviewBank(sample,p).length,2);toggleBookmark(p,sample[0][0]);assert.equal(reviewBank(sample,p).length,1);assert.equal(p[sample[0][0]].attempts,2);assert.equal(p[sample[0][0]].correct,1);assert.equal(summarize(sample,JSON.parse(JSON.stringify(p))).attempted,2);
const req=(path,opts)=>new Request('http://127.0.0.1:8787'+path,opts);for(const path of ['/','/styles.css','/app.js','/content.js','/progress.js','/resources/thyroid-listening-transcripts.txt',...slides.map(s=>'/'+s.file)]){const r=await worker.fetch(req(path));assert.equal(r.status,200);assert.ok((await r.arrayBuffer()).byteLength>0)}
assert.deepEqual(await (await worker.fetch(req('/api/tutor/status'))).json(),{configured:false});
assert.equal((await worker.fetch(req('/api/tutor',{method:'POST',body:'{}'}))).status,503);
assert.equal((await worker.fetch(req('/api/tutor',{method:'POST',body:'{}'}),{GEMINI_API_KEY:'test-not-real'})).status,403);
assert.equal((await worker.fetch(req('/missing'))).status,404);
assert.equal((await worker.fetch(req('/.env'))).status,404);
const mockEnv={GEMINI_API_KEY:'test-not-real'},sameOrigin={Origin:'http://127.0.0.1:8787','Content-Type':'application/json'};
const post=(body,headers=sameOrigin)=>req('/api/tutor',{method:'POST',headers,body,...(body instanceof ReadableStream?{duplex:'half'}:{})});
let noCalls=globalThis.fetch;globalThis.fetch=async()=>{throw Error('Invalid payload reached provider')};
try{
 assert.equal((await worker.fetch(post('x'.repeat(4097)),mockEnv)).status,413);
 assert.equal((await worker.fetch(post(JSON.stringify({question:'🙂'.repeat(1100)})),mockEnv)).status,413);
 let cancelled=false,emitted=0;
 const oversized=new ReadableStream({pull(c){c.enqueue(new Uint8Array(2048));emitted++},cancel(){cancelled=true}});
 assert.equal((await worker.fetch(post(oversized),mockEnv)).status,413);
 assert.ok(cancelled);assert.ok(emitted<6);
 assert.equal((await worker.fetch(post('{oops'),mockEnv)).status,400);
 assert.equal((await worker.fetch(post(JSON.stringify({question:'  '})),mockEnv)).status,400);
 assert.equal((await worker.fetch(post(JSON.stringify({question:'a'.repeat(1001)})),mockEnv)).status,400);
 assert.equal((await worker.fetch(post('{}',{Origin:sameOrigin.Origin,'Content-Type':'text/plain'}),mockEnv)).status,415);
}finally{globalThis.fetch=noCalls}
let old=globalThis.fetch;globalThis.fetch=async(url,options)=>{assert.match(url,/generativelanguage.googleapis.com/);assert.equal(options.headers['x-goog-api-key'],'test-not-real');assert.equal(JSON.parse(options.body).contents[0].parts[0].text,'What is colloid?');return Response.json({candidates:[{content:{parts:[{text:'Mocked, not live provider response.'}]}}]})};
try{let res=await worker.fetch(req('/api/tutor',{method:'POST',headers:{Origin:'http://127.0.0.1:8787','Content-Type':'application/json'},body:JSON.stringify({question:'What is colloid?'})}),{GEMINI_API_KEY:'test-not-real'});assert.equal(res.status,200);assert.equal((await res.json()).answer,'Mocked, not live provider response.');for(let i=0;i<4;i++)assert.equal((await worker.fetch(post(JSON.stringify({question:'What is colloid?'})),mockEnv)).status,200);assert.equal((await worker.fetch(post(JSON.stringify({question:'What is colloid?'})),mockEnv)).status,429)}finally{globalThis.fetch=old}
console.log('PASS: content integrity, static assets, offline status, same-origin guard, secret path, bounded request body, input validation, per-instance rate limit, mocked Gemini response.');
