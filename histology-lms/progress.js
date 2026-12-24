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
