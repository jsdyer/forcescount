'use strict';
const el=id=>document.getElementById(id);
const put=(id,value)=>{el(id).textContent=value};
function node(tag,txt='',cls=''){const n=document.createElement(tag);n.textContent=txt;n.className=cls;return n}
const n=v=>v.toLocaleString('en-CA'), delta=v=>v>0?'+'+n(v):n(v);
const percent=(a,b)=>(a*100/b).toFixed(1)+'%';
const labels=['Regular Force','Average paid strength','Regular Force intake','External intake','Internal transfers'];
const choices=[0,1,5,3,4];
function bars(id,rows){
  let list=el(id);list.replaceChildren();
  rows.forEach(([name,value,portion])=>{
    const block=node('div','','barline');block.append(node('span',name),node('span',value));
    const track=node('div','','track'),bar=node('i');bar.style.width=Math.min(portion*100,100)+'%';track.append(bar);list.append(block,track)
  })
}
function render(){
 const staff=evidence.staff[el('when').selectedIndex],r=staff.rows;
 const index=el('pick').selectedIndex,{actual:a,target:t}=r[choices[index]];
 const fy=Number(staff.date.slice(0,4))-(Number(staff.date.slice(5,7))<4?1:0);
 put('label',labels[index]+' · '+(index>1?'April '+fy+' to ':'')+staff.date);
 put('num',n(a));
 put('gap',percent(a,t)+' of '+n(t)+' · '+n(Math.abs(t-a))+(a<t?' below':a>t?' above':' from')+(index===0?' authorized strength':' target'));
 put('note',[
  'The headcount includes people still in training. Switch to intake to see how many entered this fiscal year.',
  'DND lists '+n(r[2].actual)+' members in total. This target measures how many were paid in an average month over the previous year.',
  n(r[3].actual)+' external entries plus '+n(r[4].actual)+' internal transfers. To calculate growth we would also need the number who left.',
  'Direct entries plus transfers from the Supplementary Reserve, Canadian Rangers and Cadet Organizations Administration and Training Service.',
  'These people moved from the Primary Reserve into the Regular Force. They already served in the Canadian Armed Forces.'
 ][index]);
 const filled=Math.min(100,Math.round(a*100/t));
 el('formation').replaceChildren(...Array.from({length:100},(_,i)=>node('i','',i<filled?'person':'person open')));
 put('scale',filled+' of 100 marks filled. Each represents 1% of the goal, about '+n(Math.round(t/100))+' people.'+(a>t?' Display capped at 100%.':''));
 const intake=el('group').selectedIndex;
 const groups=r.filter(row=>row.measure===(intake?'intake':'strength')+'_by_occupation_authority');
 bars('groups',groups.map(g=>[g.series,n(g.actual)+(intake?' of '+n(g.target):'')+' · '+percent(g.actual,g.target||r[0].actual),g.actual/(g.target||r[0].actual)]));
 put('gnote',staff.date+' · Other covers shared occupations including communications, medical and logistics. '+(intake?'Each bar uses its group’s own fiscal-year target.':'All four groups together account for '+n(r[0].actual)+' members.'));
 const h=staff.years,max=Math.max(...h.map(y=>y.enrolment));
 bars('joining',h.map(y=>[y.fiscal_year,n(y.enrolment),y.enrolment/max]));
 put('joins',h.at(-1).fiscal_year+' compared with '+h.at(-2).fiscal_year+' · '+delta(h.at(-1).enrolment-h.at(-2).enrolment)+' external enrolments.');
}
evidence.staff.forEach((s,i)=>el('when').add(new Option(s.date+(evidence.staff.filter(t=>t.date===s.date).length>1?' · saved '+s.seen.slice(0,16)+' UTC':''),i)));
['pick','when','group'].forEach(id=>el(id).onchange=render);
const full=['General and flag officers','Colonel / Captain (Navy)','Lieutenant-colonel / Commander','Major / Lieutenant-commander','Captain / Lieutenant (Navy)','Lieutenant / Sub-lieutenant','Second lieutenant / Acting sub-lieutenant','Officer / naval cadet','Chief warrant officer / Chief petty officer 1st class','Master warrant officer / Chief petty officer 2nd class','Warrant officer / Petty officer 1st class','Sergeant / Petty officer 2nd class','Master corporal / Master sailor','Corporal / Sailor 1st class','Private / Aviator / Sailor 2nd or 3rd class'];
const book=()=>evidence.books[el('edition').selectedIndex];
function count(b,y){
 const i=b.years.indexOf(Number(y)),rank=el('rank').value;
 if(i<0)return null;
 return rank==='all'?Object.values(b.series).reduce((total,s)=>total+s[i],0):b.series[rank]?.[i]??null;
}
function setup(){
 const b=book(),old=el('rank').value;
 el('rank').replaceChildren(new Option('All published ranks','all'));
 Object.keys(b.series).forEach((k,i)=>el('rank').add(new Option(full[i]+' ('+k+')',k)));
 if(old in b.series)el('rank').value=old;
 ['start','finish'].forEach((id,i)=>{
   const v=+el(id).value;el(id).replaceChildren(...b.years.map(y=>new Option(y,y)));
   el(id).value=b.years.includes(v)?v:b.years.at(i?-1:-2)
 });draw()
}
function draw(){
 const b=book(),a=+el('start').value,z=+el('finish').value;
 const vals=b.years.map(y=>count(b,y)),max=Math.max(...vals);
 put('verdict',n(count(b,a))+' in '+a+' → '+n(count(b,z))+' in '+z+' ('+delta(count(b,z)-count(b,a))+')');
 el('timeline').replaceChildren();el('rows').replaceChildren();
 b.years.forEach((y,i)=>{
   const bar=node('button','',''+([a,z].includes(y)?'marked':''));
   bar.title=y+' · '+n(vals[i]);bar.setAttribute('aria-label','Compare with '+bar.title);bar.style.height=(100*vals[i]/max)+'%';bar.onclick=()=>{el('finish').value=y;draw();el('timeline').children[i].focus({preventScroll:true})};el('timeline').append(bar);
   const tr=node('tr');tr.append(node('td',y),node('td',n(vals[i])),node('td',i?delta(vals[i]-vals[i-1]):'—'));el('rows').append(tr);
 });
 document.querySelector('.ends').replaceChildren(node('span',b.years[0]),node('span','Select a bar to compare'),node('span',b.years.at(-1)));
 const alt=evidence.books.find(k=>k!==b);
 const overlap=alt&&b.years.filter(y=>count(alt,y)!==null);
 const y=overlap?.includes(z)?z:overlap?.at(-1);
 put('revision',y?'Same year, two editions. For March 31, '+y+', the '+b.edition+' table gives '+n(count(b,y))+'. The '+alt.edition+' table gives '+n(count(alt,y))+'. These are versions of the same count.':'No matching year in another edition.');
 el('ranklink').href=b.url;
}
evidence.books.forEach((b,i)=>el('edition').add(new Option(b.edition,i)));
['rank','start','finish'].forEach(id=>el(id).onchange=draw);el('edition').onchange=setup;
setup();render();
