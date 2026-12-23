import http from 'node:http';
import worker from './dist/server/index.js';
const port=Number(process.env.PORT||8787);
http.createServer(async(req,res)=>{try{let input=await Array.fromAsync(req),request=new Request('http://127.0.0.1:'+port+req.url,{method:req.method,headers:req.headers,...(['GET','HEAD'].includes(req.method)?{}:{body:Buffer.concat(input)})});let r=await worker.fetch(request,process.env);res.writeHead(r.status,Object.fromEntries(r.headers));res.end(Buffer.from(await r.arrayBuffer()))}catch{res.writeHead(500);res.end('Server error')}}).listen(port,'127.0.0.1',()=>console.log('HistoLab: http://127.0.0.1:'+port));
