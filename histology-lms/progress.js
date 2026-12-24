// Stable per-question tracking. Only learner actions mutate the caller's local state.
export function recordAttempt(progress,id,correct,now=Date.now()){
 const prior=progress[id]||{};progress[id]={...prior,attempts:(prior.attempts||0)+1,correct:(prior.correct||0)+(correct?1:0),lastCorrect:!!correct,lastAt:now};return progress[id]
}
export function toggleBookmark(progress,id){
 const prior=progress[id]||{};progress[id]={...prior,bookmarked:!prior.bookmarked};return progress[id].bookmarked
}
export function reviewBank(questions,progress,kind='all'){
 return questions.filter(q=>{const p=progress[q[0]]||{};return kind==='missed'?p.lastCorrect===false:kind==='bookmarked'?!!p.bookmarked:p.lastCorrect===false||!!p.bookmarked})
}
export function summarize(questions,progress){
 const rows=questions.map(q=>progress[q[0]]||{});return {total:rows.length,attempted:rows.filter(p=>p.attempts>0).length,latestCorrect:rows.filter(p=>p.lastCorrect===true).length,missed:rows.filter(p=>p.lastCorrect===false).length,bookmarked:rows.filter(p=>p.bookmarked).length,review:rows.filter(p=>p.lastCorrect===false||p.bookmarked).length}
}

// Exam drafts store stable IDs and original option indices, not copied questions.
// A Fisher–Yates shuffle allows reproducible deterministic tests.
export function shuffled(items,random=Math.random){
 const a=[...items];for(let i=a.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a;
}
export const examQuota={structure:8,function:6,clinical:6};
export function createExam(sets,random=Math.random,now=Date.now()){
 let items=[];
 for(const [topic,count] of Object.entries(examQuota)){
  const bank=sets.find(s=>s.id===topic)?.questions||[];
  if(bank.length<count)throw Error('Insufficient questions for '+topic);
  items.push(...shuffled(bank,random).slice(0,count).map(q=>({id:q[0],topic,order:shuffled([0,1,2,3],random)})));
 }
 return {v:1,started:now,items:shuffled(items,random),answers:{},flags:[],current:0};
}
export function validExam(exam,sets){
 if(!exam||exam.v!==1||!Array.isArray(exam.items)||exam.items.length!==20||!exam.answers||typeof exam.answers!=='object'||Array.isArray(exam.answers)||!Array.isArray(exam.flags)||!Number.isInteger(exam.current)||exam.current<0||exam.current>=20)return false;
 const ids=new Set(exam.items.map(i=>i?.id));if(ids.size!==20)return false;
 for(const [topic,count] of Object.entries(examQuota)){
  const available=new Set((sets.find(s=>s.id===topic)?.questions||[]).map(q=>q[0]));
  const matching=exam.items.filter(i=>i?.topic===topic);
  if(matching.length!==count||matching.some(i=>!available.has(i.id)||!Array.isArray(i.order)||i.order.length!==4||[0,1,2,3].some(n=>!i.order.includes(n))))return false;
 }
 return Object.entries(exam.answers).every(([id,value])=>ids.has(id)&&Number.isInteger(value)&&value>=0&&value<4)&&exam.flags.every(id=>ids.has(id))&&new Set(exam.flags).size===exam.flags.length;
}
export function examSummary(exam,questions){
 if(!exam||!Array.isArray(exam.items))throw Error('Invalid exam');
 const byId=new Map(questions.map(q=>[q[0],q]));let correct=0,answered=0;
 const rows=exam.items.map(item=>{
  const q=byId.get(item.id);if(!q)throw Error('Question no longer exists');
  const answer=exam.answers[item.id]??null;
  const outcome=answer===null?'blank':answer===q[3]?'correct':'incorrect';
  if(outcome!=='blank')answered++;if(outcome==='correct')correct++;
  return {...item,q,answer,outcome};
 });
 const topics=Object.keys(examQuota).map(id=>{const items=rows.filter(r=>r.topic===id);return {id,total:items.length,correct:items.filter(r=>r.outcome==='correct').length,answered:items.filter(r=>r.outcome!=='blank').length}});
 return {correct,answered,blank:rows.length-answered,total:rows.length,percent:Math.round(correct/rows.length*100),rows,topics};
}
