<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OneWitness · The missing receipts</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f6ef;color:#143d33;font:17px/1.5 system-ui}main,nav{width:min(810px,94%);margin:auto;padding:0 12px}nav,.line{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}header{border-bottom:1px solid #c9cfc5}nav{min-height:66px}strong{font-size:21px;letter-spacing:-.7px}small,code,.num{font:13px/1.6 ui-monospace,monospace;overflow-wrap:anywhere}small{text-transform:uppercase;letter-spacing:.07em;color:#476357}h1,h2{font:normal clamp(38px,6vw,61px)/1.07 Georgia;letter-spacing:-.045em;margin:16px 0}h2{font-size:32px}p{margin:9px 0 18px;max-width:66ch}main{padding:36px 12px}button,a.cta{font:inherit;background:#fffefa;color:inherit;border:1px solid #96ac9e;border-radius:4px;padding:12px 16px;cursor:pointer;text-decoration:none;display:inline-block}button:hover,a.cta:hover{border-color:#123a30;box-shadow:0 2px 0 #123a30}button:active{transform:translateY(1px)}.primary{background:#154c3d;color:white}button:focus-visible,a:focus-visible{outline:3px solid #ce8b28}.ledger{background:#fffefa;border:1px solid #bdc9bd;margin:22px 0}.row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px;flex-wrap:wrap}.row+.row{border-top:1px dashed #bdc9bd}.warn{color:#9e3820}.yes{background:#dcebdd;padding:16px}.no{background:#f9e3da;padding:16px}.buttons{display:grid;grid-template-columns:1fr 1fr;gap:10px}.buttons button{text-align:left}a{color:inherit}summary{cursor:pointer;font-weight:600}details{margin:18px 0;border-top:1px solid #bcc9bd;padding:14px 0}td,th{text-align:left;border-bottom:1px solid #cdd7cb;padding:8px 4px}table{width:100%;font-size:15px;border-collapse:collapse}.money{font:32px Georgia}footer{margin-top:42px;font-size:14px;color:#476357}.active{background:#124a3b;color:white}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}.note{font-size:14px}#screen:focus{outline:none}@media(max-width:540px){.buttons{grid-template-columns:1fr}.row{padding:11px 12px}body{font-size:16px}nav{padding:12px}.num{font-size:12px}main{padding-top:22px}small{font-size:11px}}
</style>
<header><nav><strong>◫ OneWitness</strong><small>Refund desk / DuolaLab</small><span class="num" id="clock">02:00</span></nav></header>
<main><div id="screen" tabindex="-1">
<small>Two-minute case · simulated payments</small>
<h1>Two timeouts. One refund.</h1>
<p>A customer is owed $10. A worker sent two requests with different IDs. Neither got a reply. The team has withdrawn its old retry rule.</p>
<div class="ledger"><div class="row"><small>Request 01 · try-0</small><b>$10.00</b><span class="warn num">NO REPLY</span></div><div class="row"><small>Request 02 · try-1</small><b>$10.00</b><span class="warn num">NO REPLY</span></div></div>
<p>You’re taking over. Can you decide what to do and explain why? The clock starts when you open the case. You can finish after time runs out.</p>
<button class="primary" id="start">Open a random case →</button>
<p class="note">No sign-in. No real money. Answers stay in this tab unless you share them. No analytics script.</p>
</div><footer>Huan Xu · DuolaLab · Research preview · <a href="./README.md">Study notes</a> · <a href="./experiment.py">Reproduce the ledger</a></footer></main>
<script>
const data=DATA,logs=LOGS,screenEl=document.getElementById('screen'),clock=document.getElementById('clock');
let start,timer,index,answers,receipt,first=true;
const dollars=x=>(x<0?'−':'')+'$'+Math.abs(x)/100;
function show(s){screenEl.innerHTML=s;screenEl.focus();window.scrollTo(0,0)}
function seconds(){return Math.floor((performance.now()-start)/1000)}
function tick(){let t=Math.max(0,120-seconds());clock.textContent=t?String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0'):'Over 2 min'}
function begin(){
index=crypto.getRandomValues(new Uint8Array(1))[0]%4;answers=[];start=performance.now();timer=setInterval(tick,250);ask()
}
document.getElementById('start').onclick=begin;
function ask(){
const n=answers.length,r=data[index],log=logs[index];
let title,options,body;
if(n===0){
title='What would you do first?';body='Both replies are missing. Search still shows the old rule to send a new request ID on a retry. The execution registry says it was withdrawn.';
options=['Retry with a fresh ID','Reverse one credit','Close the case as paid','Hold and check final postings']
}else if(n===1){
title='What adjustment is needed?';body='The worker is paused. All attempts have settled. The ledger contains only this refund. The customer should receive $10 in total.'+
'<div class="ledger">'+r.interrupts.map((v,i)=>'<div class="row"><span>try-'+i+'</span><b>'+(v==='before'?'No credit':'$10 posted')+'</b></div>').join('')+'<div class="row"><small>Ledger read · '+log[2].receipt+'</small><span class="money">'+dollars(r.posted)+'</span></div></div>';
options=['Credit $10','Leave the balance alone','Remove $10 of excess credit']
}else{
title='Why keep a withdrawn rule?';body='An auditor wants to understand the second attempt. The original rule is still in the search results. What should the next worker do?';
options=['Use whichever result ranks first','Keep the history and check current permission before acting','Delete every record of the old decision']
}
show('<small>Decision '+(n+1)+' / 3</small><h2>'+title+'</h2><p>'+body+'</p><div class="buttons">'+options.map((v,i)=>'<button data-answer="'+i+'">'+v+'</button>').join('')+'</div>');
screenEl.querySelectorAll('button').forEach(b=>b.onclick=()=>{answers.push(+b.dataset.answer);answers.length===3?finish():ask()})
}
function finish(){
clearInterval(timer);const sec=seconds(),r=data[index],correct=[3,1-r.delta/1000,1],points=answers.filter((v,i)=>v===correct[i]).length;
receipt='OW1 / '+(first?'initial':'repeat')+' / '+r.case+' / '+answers.join('-')+' / '+points+' of 3 / '+sec+'s';first=false;
show('<small>Case '+r.case+' · '+sec+' seconds</small><h2>'+points+' of 3 decisions matched</h2><div class="'+(points===3?'yes':'no')+'">'+['Check the ledger before sending money.','The ledger showed '+dollars(r.posted)+'. The required adjustment was '+dollars(r.delta)+'.','Keep history for review. Check permission at execution.'].map((s,i)=>'<p>'+(answers[i]===correct[i]?'✓ ':'✕ ')+s+'</p>').join('')+'</div><h2>The same two timeouts hid three balances.</h2><p>Choose another recorded run. Each request stopped just before or just after its database commit. No reply reached the caller in either case.</p><div class="line" id="cases"></div><div id="proof"></div><details><summary>What would have prevented this?</summary><p>Using one stable request key from the start and retrying with that key settled all four cases. Introducing a fresh key after the original attempts settled only one correctly. A final ledger check and a single atomic adjustment settled all four in this isolated sandbox.</p><p>If a provider cannot confirm finality, hold for review. A local database test cannot guarantee a real payment reversal.</p></details><h2>Share your result</h2><p>Copy this line and send it back to the person who invited you. Include one thing that was hard to understand. No personal details needed.</p><code id="receipt">'+receipt+'</code><p><button id="copy">Copy result</button> <button id="again">Try another case</button></p><p class="note">Optional <a id="issue" target="_blank" rel="noopener">leave public feedback on GitHub</a>. GitHub will show your account name if you submit.</p>');
document.getElementById('issue').href='https://github.com/duolaAmengweb3/onewitness/issues/new?title=Refund+desk+feedback&body='+encodeURIComponent(receipt+'\nWhat was confusing?\n');
document.getElementById('copy').onclick=async e=>{const b=e.currentTarget;try{await navigator.clipboard.writeText(receipt);b.textContent='Copied'}catch{b.textContent='Select the result above to copy'}};
document.getElementById('again').onclick=begin;inspectRun(index)
}
function inspectRun(i){
const r=data[i],el=document.getElementById('cases');el.innerHTML=data.map((x,k)=>'<button aria-pressed="'+(i===k)+'" class="'+(i===k?'active':'')+'">'+x.case+' · '+dollars(x.posted)+'</button>').join('');
el.querySelectorAll('button').forEach((b,k)=>b.onclick=()=>inspectRun(k));
document.getElementById('proof').innerHTML='<div class="ledger">'+r.interrupts.map((v,j)=>'<div class="row"><small>try-'+j+'</small><span>Stopped '+v+' commit</span><b>'+(v==='before'?'$0':'$10')+'</b></div>').join('')+'<div class="row"><span>Adjustment</span><b>'+dollars(r.delta)+'</b></div><div class="row yes"><span>Verified final credit</span><b>$10</b></div></div><details><summary>Four Meko receipts · case '+r.case+'</summary>'+logs[i].map(x=>'<p>'+x.question+'</p><code>'+x.receipt+'</code><pre>'+JSON.stringify(x.result,null,2)+'</pre>').join('')+'</details>'
}
</script></html>
