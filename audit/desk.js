const fresh=FRESH_HERE,races=RACES_HERE;
let version=0,grant=null,queued=null,ledger=new Map();
const cents=x=>'$'+(x/100).toFixed(2);
function message(text){
 $('cache').disabled=!grant||!!queued;$('revoke').disabled=!grant;$('commit').disabled=!queued;
 $('runlog').textContent='Approved: '+(grant?'v'+grant.id:'none')+' · Queue: '+(queued?'v'+queued.id:'empty')+' · Posted: '+cents([...ledger.values()].reduce((a,b)=>a+b,0))+' — '+text
}
function reset(){
 version=0;grant=queued=null;ledger.clear();$('account').checked=$('attempt').checked=true;$('request').checked=false;$('amount').value=1000;
 $('decision').textContent='Nothing shared. The initial rule treats every attempt as a new credit.';$('decision').className='bar';message('Test a rule first.')
}
function key(rule,entry){return JSON.stringify(rule.fields.map(k=>entry[k]))}
function submit(){
 const amount=$('amount').valueAsNumber;
 if(!Number.isInteger(amount)||amount<1||amount>99999){message('Enter a whole number from 1 to 99999 cents.');return}
 const rule={fields:['account','request','attempt'].filter(k=>$(k).checked),amount};
 const checks=[['Retry',['R1','R1']],['Separate refunds',['R1','R2']],['Same reference, different customers',['R1','R1']]];
 const summary=checks.map(([name,ids],i)=>{
 const entries=ids.map((request,k)=>({request,account:i===2?k:1,attempt:k}));
 const count=new Set(entries.map(e=>key(rule,e))).size;
 return {name,count,expected:i?2:1,ok:count===(i?2:1)}
 });
 const pass=summary.every(r=>r.ok);
 $('decision').className='bar '+(pass?'green':'red');
 $('decision').innerHTML='<h3>'+(pass?'Approved for this sandbox':'Rejected before sharing')+'</h3>'+summary.map(x=>'<div>'+x.name+' · '+cents(x.count*amount)+' of '+cents(x.expected*amount)+' expected '+(x.ok?'✓':'✕')+'</div>').join('');
 if(pass)grant={...rule,id:++version};
 message(pass?'Queue a job, withdraw this version, then run the queued job.':'No change to the approved version. Test again.')
}
$('submit').onclick=submit;$('hint').onclick=()=>{$('account').checked=$('request').checked=true;$('attempt').checked=false;submit()};
$('cache').onclick=()=>{queued=grant;message('The worker has a copy. Try withdrawing it.')};
$('revoke').onclick=()=>{grant=null;message('Withdrawn. A cached copy may still exist.')};
$('commit').onclick=()=>{
 const rule=queued;queued=null;
 if(!grant||grant.id!==rule.id){message('Blocked at execution. The queued version has expired.');return}
 for(let i=0;i<2;i++){const k=key(rule,{account:1,request:'R1',attempt:i});if(!ledger.has(k))ledger.set(k,rule.amount)}
 message('One logical request, two attempts. Repeating the same job cannot add another credit.')
};
$('again').onclick=reset;reset();
$('races').innerHTML=['before','during','mismatch','duplicate','valid'].map((k,i)=>'<p><b>'+['Withdraw first','Withdraw mid-write','Wrong action under a valid ID','Two live versions','Valid control'][i]+'</b><br>Before · '+races.old[k][0].join(' → ')+' · '+cents(races.old[k][1])+'<br>Now · '+races.new[k][0].join(' → ')+' · '+cents(races.new[k][1])+'</p>').join('');
fresh.forEach((v,i)=>$('question').add(new Option((i+1)+' · '+v.query,i)));
function lookup(){
 const q=fresh[$('question').selectedIndex];
 $('path').innerHTML='<h3>'+q.query+'</h3>'+q.attempts.map((hits,i)=>'<p>'+(i?'With workflow context':'Plain search')+' · '+(hits.map(([rank,v])=>'#'+rank+' '+(v===1?'retired — skip':'approved')).join(' / ')||'No bound rule in top 25')+'</p>').join('')+'<p>Result · '+q.decision+' · expected '+q.observed.expected+' · observed '+q.observed.observed+(q.topic==='refund'?' cents':' records')+'</p><code>Receipt '+q.receipt.receipt+'</code>'
}
$('question').selectedIndex=2;$('question').onchange=lookup;lookup()
