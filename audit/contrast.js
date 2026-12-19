const comparison=COMPARE_HERE,ranking=RANK_HERE;
function compare(which){
const choices=['Old version','First search hit','Approved version','Local copy'];
$('policies').replaceChildren(...choices.map((text,i)=>{let b=document.createElement('button');b.textContent=text;b.setAttribute('aria-pressed',i===which);b.onclick=()=>compare(i);return b}));
let failed=comparison.filter(r=>{
const topic=r.id.split('-')[0];
const first=ranking[topic][0];
const key=['old',first===1?'old':'approved','approved','local'][which];
return !r[key].ok});
$('counter').innerHTML='<div class="big">'+failed.length+' / 12 failed</div><p>'+[ 'The same three methods that failed the original review.','The first hit was current for migration and export. The refund rule was stale.','Check the active revision and artifact before running a method.','A pinned copy tied the approved version. It received the same correction directly.'][which]+'</p><code>'+(failed.length?'Failed — '+failed.map(r=>r.id).join(', '):'All twelve results matched the contract.')+'</code>';
}
compare(1)
