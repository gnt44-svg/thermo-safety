'use strict';
// Port of the v1.2.7 Python formula and thresholds. No network calls for calculation.
function calculate(ta,rh){
  const tw=ta*Math.atan(0.151977*Math.sqrt(rh+8.313659))+Math.atan(ta+rh)-Math.atan(rh-1.67633)+0.00391838*rh**1.5*Math.atan(0.023101*rh)-4.686035;
  return -0.2442+0.55399*tw+0.45535*ta-0.0022*tw**2+0.00278*tw*ta+3;
}
function classify(at){
  if(at>=38)return ['위험','#C62828','#FFF1F2','danger','긴급조치 작업 외 옥외작업 중지 권고'];
  if(at>=35)return ['경고','#C2410C','#FFF7ED','warning','무더위 시간대 옥외작업 중지 권고'];
  if(at>=33)return ['주의','#997000','#FFFBEB','caution','작업시간대 조정 또는 옥외작업 단축 권고'];
  if(at>=31)return ['관심','#005486','#EFF6FF','info','냉방·통풍 및 온열질환 예방조치 확인'];
  return ['관심 기준 미만','#64748B','#F8FAFC','info','작업환경 및 복사열 위험 별도 확인'];
}
function rounded(ta,rh){return Number(calculate(ta,rh).toFixed(1));}
if(typeof module!=='undefined')module.exports={calculate,classify,rounded};
if(typeof document!=='undefined'){
 const el=id=>document.getElementById(id);
 function symbol(kind){const shapes={danger:'<path d="M9 2h10l7 7v10l-7 7H9l-7-7V9Z"/>',warning:'<path d="M14 2 27 25H1Z"/>',caution:'<circle cx="14" cy="14" r="12"/>',info:'<circle cx="14" cy="14" r="12"/>'};return `<svg width="26" height="26" viewBox="0 0 28 28" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">${shapes[kind]}${kind==='info'?'<path d="M14 13v7 M14 8v.5"/>':'<path d="M14 9v8 M14 21v.5"/>'}</svg>`;}
 function fail(s){el('output').hidden=true;el('error').textContent=s;el('error').hidden=false;}
 el('heat-form').addEventListener('input',()=>{el('output').hidden=true;el('error').hidden=true;});
 el('heat-form').addEventListener('submit',e=>{
  e.preventDefault();const t=el('ta'),h=el('rh');if(!t.value||!h.value){fail('기온과 습도를 모두 입력하세요.');return;}
  const ta=t.valueAsNumber,rh=h.valueAsNumber;
  if(!Number.isFinite(ta)||!Number.isFinite(rh)||ta<20||rh<5||rh>100){fail('기온 20℃ 이상, 상대습도 5~100% 범위의 측정값을 입력하세요.');return;}
  const at=rounded(ta,rh);if(!Number.isFinite(at)){fail('계산할 수 없는 입력값입니다.');return;}
  const outside=ta>50;const [level,color,bg,kind,action]=outside?['검증 범위 초과','#C2410C','#FFF7ED','warning','산출식의 검증 범위를 초과하였습니다. 고열 작업환경을 별도로 평가하세요.']:classify(at);
  el('result').style.color=color;el('result').style.backgroundColor=bg;el('result-label').textContent=outside?'외삽 추정 체감온도':'추정 체감온도';el('value').textContent=at.toFixed(1)+' ℃';el('level').innerHTML=symbol(kind);el('level').append(document.createTextNode(level));el('note').textContent=`계산에 사용한 값: ${ta.toFixed(1)}℃ · ${rh.toFixed(1)}% / ${outside?'검증되지 않은 추정값 · 안전 판정 불가':'소수점 첫째 자리 반올림값 기준 · 참고 분류'}`;el('action').textContent=action;el('error').hidden=true;el('output').hidden=false;
 });
 let ready=false;
 function status(){el('status').textContent=ready?(navigator.onLine?'오프라인 준비 완료':'오프라인 모드 · 준비 완료'):(navigator.onLine?'오프라인 저장 확인 필요':'오프라인 준비 미확인');}
 async function checkReady(){try{const scope=new URL('./',location.href);const cache=await caches.open('thermo-safety-offline-v1.3.0-icon2');const required=['./','./index.html','./style.css','./app.js','./manifest.webmanifest','./icon-192.png','./icon-512.png'];const hits=await Promise.all(required.map(p=>cache.match(new URL(p,scope))));ready=Boolean(navigator.serviceWorker.controller)&&hits.every(Boolean);status();}catch(e){ready=false;status();}}
 window.addEventListener('online',status);window.addEventListener('offline',status);
 if('serviceWorker' in navigator&&'caches' in window){navigator.serviceWorker.addEventListener('controllerchange',checkReady);navigator.serviceWorker.register('./sw.js').then(()=>navigator.serviceWorker.ready).then(checkReady).catch(()=>{ready=false;status();});}else{el('status').textContent='오프라인 설치 미지원 · 현재 화면에서 계산 가능';}
}
