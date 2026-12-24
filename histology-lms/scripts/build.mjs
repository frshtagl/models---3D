import {readFile,mkdir,writeFile} from 'node:fs/promises';
const files=['index.html','styles.css','app.js','content.js','progress.js','assets/low.jpg','assets/high.jpg','assets/scallop.jpg','resources/thyroid-listening-transcripts.txt'];
const mimes={html:'text/html; charset=utf-8',css:'text/css; charset=utf-8',js:'text/javascript; charset=utf-8',jpg:'image/jpeg',txt:'text/plain; charset=utf-8'};
let map={};for(const f of files){let ext=f.split('.').pop(),data=await readFile(f);map['/'+f]={type:mimes[ext],...(ext==='jpg'?{b64:data.toString('base64')}:{text:data.toString('utf8')})}}
await mkdir('dist/server',{recursive:true});await writeFile('dist/server/index.js',(await readFile('worker.js','utf8')).replace('/*ASSET_TABLE*/ {}',JSON.stringify(map)));
try{let manifest=await readFile('.openai/hosting.json');await mkdir('dist/.openai',{recursive:true});await writeFile('dist/.openai/hosting.json',manifest)}catch{}
console.log('Built HistoLab worker: '+files.length+' assets');
