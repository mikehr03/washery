let sprache='de';
try{
const u=new URL(location.href),p=u.searchParams.get('sprache');
sprache=p||localStorage.getItem('sprache')||(navigator.language||'de').slice(0,2);
if(p){localStorage.setItem('sprache',p);u.searchParams.delete('sprache');history.replaceState(null,'',u)}
}catch(e){}
if(sprache!=='de')sprache='en';
const LOC=()=>sprache==='de'?'de-DE':'en-GB';
function U(s){
if(sprache==='de')return s;
if(s in EN)return EN[s];
for(const [r,f] of MUSTER){const m=r.exec(s);if(m&&m[0]===s)return f(m)}
return s;
}
function knoten(n){
const p=n.parentElement;
if(!p||p.closest('[data-fest],pre,script,style'))return;
if(sprache==='de'){if(n.deutsch!=null&&n.data===n.englisch)n.data=n.deutsch;return}
const a=n.data,s=a.trim();if(!s||a===n.englisch)return;
const e=U(s);if(e===s)return;
n.deutsch=a;n.englisch=a.replace(s,()=>e);n.data=n.englisch;
}
function merkmal(x){
const a=x.getAttribute('aria-label');if(!a)return;
if(sprache==='de'){if(x.englisch===a)x.setAttribute('aria-label',x.deutsch);return}
const e=U(a);if(a===x.englisch||e===a)return;
x.deutsch=a;x.englisch=e;x.setAttribute('aria-label',e);
}
function uebersetzen(w){
if(w.nodeType===3)return knoten(w);
if(w.nodeType!==1)return;
if(w.hasAttribute('aria-label'))merkmal(w);
w.querySelectorAll('[aria-label]').forEach(merkmal);
const t=document.createTreeWalker(w,4);while(t.nextNode())knoten(t.currentNode);
}
function spracheZeigen(){
document.documentElement.lang=sprache;
const k=document.querySelector('.sprache');k.textContent=sprache==='de'?'EN':'DE';k.setAttribute('aria-label',sprache==='de'?'English':'Deutsch');k.lang=sprache==='de'?'en':'de';
uebersetzen(document.body);
}
new MutationObserver(l=>l.forEach(m=>m.type==='attributes'?merkmal(m.target):m.addedNodes.forEach(uebersetzen))).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-label']});
document.querySelector('.sprache').addEventListener('click',()=>{
sprache=sprache==='de'?'en':'de';try{localStorage.setItem('sprache',sprache)}catch(e){}
spracheZeigen();if(typeof zeichnen==='function')zeichnen();
});
spracheZeigen();
