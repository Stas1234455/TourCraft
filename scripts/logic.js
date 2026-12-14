/* Pure application rules, shared by the browser and automated tests. */
(function(root){'use strict';
 const keys=['beaches','culture','nature','cuisine'];
 const normalize=s=>String(s??'').toLocaleLowerCase('ru').replace(/ё/g,'е').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
 function matchScore(ratings,preferences){const values=keys.map(k=>[Number(ratings[k]),Number(preferences[k])]);if(values.some(pair=>pair.some(v=>!Number.isFinite(v)||v<0||v>5)))throw new RangeError('Scores must be from 0 to 5');return Math.round((1-values.reduce((sum,[a,b])=>sum+Math.abs(a-b),0)/20)*100)}
 function tripCost(flight,night,nights,people,activities){return (flight+night*nights)*people+activities}
 function climateMatches(t,c){return Number.isFinite(t)&&(c==='any'||(c==='cool'&&t<15)||(c==='mild'&&t>=15&&t<25)||(c==='warm'&&t>=25))}
 function catalog(data,p={}){const q=normalize(p.q),month=Number(p.month),min=p.min;return data.filter(d=>(!q||[d.city,d.city_en,d.country,d.country_en].some(v=>normalize(v).includes(q)))&&(!p.region||d.region===p.region)&&(!p.budget||d.budget===p.budget)&&(!p.duration||d.durations.includes(p.duration))&&(!p.type||d.ratings[p.type]>=4)&&(!month||min===''||min==null||d.temperature[month-1]>=Number(min))).sort((a,b)=>p.sort==='name'?a.city.localeCompare(b.city,'ru'):b.overall-a.overall||a.city.localeCompare(b.city,'ru'))}
 function recommend(data,p){let month=Number(p.month)-1;if(!Number.isInteger(month)||month<0||month>11)return [];return data.filter(d=>(!p.budget||d.budget===p.budget)&&climateMatches(d.temperature[month],p.climate)).map(d=>({d,score:matchScore(d.ratings,p)})).sort((a,b)=>b.score-a.score||b.d.overall-a.d.overall||a.d.city.localeCompare(b.d.city,'ru'))}
 function paginate(items,page=1,size=6){const pages=Math.max(1,Math.ceil(items.length/size));page=Math.min(Math.max(Number(page)||1,1),pages);return {page,pages,items:items.slice((page-1)*size,page*size)}}
 function booking(d,p){const nights=(Date.parse(p.end)-Date.parse(p.start))/86400000,people=Number(p.people),act=Number(p.activities);const ok=!!d&&Number.isInteger(nights)&&nights>0&&Number.isInteger(people)&&people>=1&&people<=20&&String(p.activities??'').trim()!==''&&Number.isFinite(act)&&act>=0&&act<=100000;return {d,nights,people,act,ok,total:ok?tripCost(d.flight,d.night,nights,people,act):0}}
 function toggleFavorite(ids,id,limit=10){if(ids.includes(id))return {ids:ids.filter(x=>x!==id),full:false};if(ids.length>=limit)return {ids,full:true};return {ids:[...ids,id],full:false}}
 const api={matchScore,tripCost,climateMatches,catalog,recommend,paginate,booking,toggleFavorite};if(typeof module==='object'&&module.exports)module.exports=api;else root.TourLogic=api
})(typeof globalThis==='object'?globalThis:this);
