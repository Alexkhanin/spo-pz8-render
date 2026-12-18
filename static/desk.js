const byId = id => document.getElementById(id);
const filters = ['search','status','category','ordering'];
const labels = {new:'Новая',progress:'В работе',done:'Завершена'};
const nextStatus = {new:'progress',progress:'done'};
let revision = 0, selection = 0, currentId = null, controller;
const message = text => byId('message').textContent = text;
function node(tag,text) {
  const el=document.createElement(tag);
  el.textContent=text;
  return el;
}
async function api(path,method='GET',body,signal) {
  const headers={'Accept':'application/json'};
  if (method!=='GET') {
    headers['X-CSRFToken']=document.querySelector('[name=csrfmiddlewaretoken]').value;
    headers['Content-Type']='application/json';
  }
  const r=await fetch(path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),signal});
  if (r.status===204) return null;
  let data;
  try {data=await r.json();} catch {throw Error('Сервис временно недоступен. Повторите запрос.');}
  if (!r.ok) throw Error(r.status>=500?'Сервис временно недоступен. Повторите запрос.':Object.values(data).flat().join(' '));
  return data;
}
function button(text,callback) {
  const el=node('button',text);
  el.className='btn btn-sm';
  el.onclick=async()=>{el.disabled=true;try {await callback();}catch(e){message(e.message);}finally{el.disabled=false;}};
  return el;
}
async function details(id) {
  const seq=++selection;
  currentId=id;
  const [obj,events]=await Promise.all([api('/api/tickets/'+id+'/'),api('/api/tickets/'+id+'/history/')]);
  if(seq!==selection)return;
  const panel=byId('detail');
  panel.replaceChildren(node('h3',obj.title),node('p',obj.description||'Описание отсутствует'),
    node('p',obj.category_name+' · '+labels[obj.status]),node('h4','История'));
  events.forEach(e=>panel.append(node('p',new Date(e.occurred_at).toLocaleString('ru')+' · '+e.actor__username+' · '+e.action)));
}
async function loadRows() {
  const seq=++revision;
  controller?.abort();controller=new AbortController();
  const params=new URLSearchParams();
  filters.forEach(k=>{if(byId(k).value) params.set(k,byId(k).value);});
  history.replaceState(null,'','?'+params);
  byId('state').textContent='Загрузка…';
  try {
    const rows=await api('/api/tickets/?'+params,'GET',undefined,controller.signal);
    if(seq!==revision)return;
    const list=byId('rows');list.replaceChildren();
    byId('state').textContent=rows.length?'Найдено: '+rows.length:'По заданным условиям ничего не найдено.';
    for(const item of rows) {
      const row=node('article','');row.className='card card-body mb-2';
      row.append(button(item.title,()=>details(item.id)),node('p',item.category_name+' · '+labels[item.status]));
      const tools=node('div','');tools.className='actions';
      if(nextStatus[item.status]) tools.append(button('Изменить статус: '+labels[nextStatus[item.status]],async()=>{
        await api('/api/tickets/'+item.id+'/transition/','POST',{status:nextStatus[item.status]});
        await loadRows();message('Статус изменён.');
      }));
      tools.append(button('Редактировать',()=>{
        byId('record').dataset.id=item.id;byId('title').value=item.title;byId('description').value=item.description;
        byId('kind').value=item.category;byId('title').focus();
      }),button('Удалить',async()=>{
        if(!confirm('Удалить «'+item.title+'»?'))return;
        await api('/api/tickets/'+item.id+'/','DELETE');await loadRows();message('Запись удалена.');
      }));
      row.append(tools);list.append(row);
    }
    if(currentId && rows.some(r=>r.id===currentId)) await details(currentId);
    else {selection++;currentId=null;byId('detail').textContent='Выберите запись из списка.';}
  } catch(e) {if(seq===revision && e.name!=='AbortError'){byId('rows').replaceChildren();byId('detail').replaceChildren();selection++;byId('state').textContent='Ошибка загрузки. '+e.message;}}
}
async function init() {
  const cats=await api('/api/categories/');
  cats.forEach(c=>{byId('category').add(new Option(c.name,c.id));byId('kind').add(new Option(c.name,c.id));});
  const saved=new URLSearchParams(location.search);
  filters.forEach(k=>{if(saved.has(k))byId(k).value=saved.get(k);
    byId(k).addEventListener(k==='search'?'input':'change',loadRows);});
  byId('retry').onclick=loadRows;
  byId('record').onsubmit=async e=>{
    e.preventDefault();const f=e.currentTarget, id=f.dataset.id;
    const payload={title:byId('title').value,description:byId('description').value,category:byId('kind').value};
    try {await api('/api/tickets/'+(id?id+'/':''),id?'PATCH':'POST',payload);
      f.reset();delete f.dataset.id;await loadRows();message('Изменения сохранены.');
    } catch(err){message(err.message);}
  };
  await loadRows();
}
init().catch(e=>{byId('state').textContent='Ошибка загрузки. '+e.message;byId('retry').onclick=()=>location.reload();});

