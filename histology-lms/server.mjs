import http from 'node:http';
import worker from './dist/server/index.js';
const portIndex=process.argv.indexOf('--port');
const port=Number(portIndex>=0?process.argv[portIndex+1]:(process.env.PORT||8787));
if(!Number.isInteger(port)||port<1||port>65535)throw Error('Invalid port');
const MAX_BODY=4096;
function tooLarge(req,res){
 res.writeHead(413,{'Content-Type':'application/json','Cache-Control':'no-store','Connection':'close'});res.end(JSON.stringify({error:'Question too large'}));req.resume();
}
http.createServer(async(req,res)=>{
 try{
  const input=[];let bytes=0;
  if(Number(req.headers['content-length']||0)>MAX_BODY){tooLarge(req,res);return}
  for await(const chunk of req){bytes+=chunk.length;if(bytes>MAX_BODY){tooLarge(req,res);return}input.push(chunk)}
  const request=new Request('http://127.0.0.1:'+port+req.url,{method:req.method,headers:req.headers,...(['GET','HEAD'].includes(req.method)?{}:{body:Buffer.concat(input)})});
  const r=await worker.fetch(request,process.env);res.writeHead(r.status,Object.fromEntries(r.headers));res.end(Buffer.from(await r.arrayBuffer()));
 }catch{if(!res.headersSent){res.writeHead(500);res.end('Server error')}}
}).listen(port,'127.0.0.1',()=>console.log('HistoLab: http://127.0.0.1:'+port));
