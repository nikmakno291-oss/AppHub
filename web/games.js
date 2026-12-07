"use strict";
const GAME_CATALOG=[
{id:"cs2",name:"Counter-Strike 2",price:"Бесплатная",genre:"Шутер",players:"Сетевая",description:"Тактический соревновательный шутер.",steam:730,store:"https://store.steampowered.com/app/730/",tags:["Тактика","Командная игра","Киберспорт"]},
{id:"dota2",name:"Dota 2",price:"Бесплатная",genre:"MOBA",players:"Сетевая",description:"Командная стратегия с матчами 5 на 5.",steam:570,store:"https://store.steampowered.com/app/570/",tags:["Стратегия","Командная игра"]},
{id:"pubg",name:"PUBG: BATTLEGROUNDS",price:"Бесплатная",genre:"Королевская битва",players:"Сетевая",description:"Тактическая королевская битва.",steam:578080,store:"https://store.steampowered.com/app/578080/",tags:["Выживание","Команды"]},
{id:"gta5",name:"Grand Theft Auto V",price:"Платная",genre:"Экшен / Открытый мир",players:"Одиночная и сетевая",description:"Криминальный экшен с открытым миром.",steam:271590,store:"https://store.steampowered.com/app/271590/",tags:["Открытый мир","Экшен","Сюжет"]},
{id:"cyberpunk",name:"Cyberpunk 2077",price:"Платная",genre:"RPG",players:"Одиночная",description:"Сюжетная ролевая игра в футуристическом мегаполисе.",steam:1091500,store:"https://store.steampowered.com/app/1091500/",tags:["RPG","Сюжет","Открытый мир"]},
{id:"witcher3",name:"The Witcher 3: Wild Hunt",price:"Платная",genre:"RPG",players:"Одиночная",description:"Фэнтезийное приключение с большим открытым миром.",steam:292030,store:"https://store.steampowered.com/app/292030/",tags:["Фэнтези","Сюжет"]},
{id:"stardew",name:"Stardew Valley",price:"Платная",genre:"Симулятор",players:"Одиночная и кооператив",description:"Симулятор фермы, исследований и общения.",steam:413150,store:"https://store.steampowered.com/app/413150/",tags:["Симулятор","Кооператив"]},
{id:"terraria",name:"Terraria",price:"Платная",genre:"Песочница",players:"Одиночная и сетевая",description:"Исследование мира, строительство и приключения.",steam:105600,store:"https://store.steampowered.com/app/105600/",tags:["Песочница","Выживание"]}
];
const GAME_REVIEWS_KEY="apphub.gameReviews.v1";
function gameReviews(){try{return JSON.parse(localStorage.getItem(GAME_REVIEWS_KEY)||"{}")}catch{return{}}}
function saveGameReview(id,rating,review){const all=gameReviews();all[id]={rating,review:review.slice(0,500)};localStorage.setItem(GAME_REVIEWS_KEY,JSON.stringify(all))}
function renderGameCatalog(){
 const root=document.getElementById("app-grid"),empty=document.getElementById("empty-state"),q=document.getElementById("search").value.trim().toLowerCase(),reviews=gameReviews();
 let games=GAME_CATALOG.filter(g=>(g.name+" "+g.genre+" "+g.description+" "+g.tags.join(" ")).toLowerCase().includes(q));
 const sort=document.getElementById("sort-filter").value;if(sort==="az")games.sort((a,b)=>a.name.localeCompare(b.name,"ru"));if(sort==="rating")games.sort((a,b)=>(reviews[b.id]?.rating||0)-(reviews[a.id]?.rating||0));
 root.innerHTML="";empty.hidden=games.length>0;
 games.forEach(g=>{const mine=reviews[g.id],card=document.createElement("article");card.className="app-card game-card";
 const cover=document.createElement("img");cover.className="game-cover";cover.src="https://cdn.akamai.steamstatic.com/steam/apps/"+g.steam+"/header.jpg";cover.alt="Обложка "+g.name;cover.loading="lazy";cover.onerror=()=>cover.classList.add("cover-fallback");
 const info=document.createElement("div");info.className="game-info";const badges=document.createElement("div");badges.className="game-badges";
 const price=document.createElement("span");price.className="game-price "+(g.price==="Бесплатная"?"free":"paid");price.textContent=g.price;const genre=document.createElement("span");genre.className="game-genre";genre.textContent=g.genre;badges.append(price,genre);
 const title=document.createElement("h3");title.textContent=g.name;const desc=document.createElement("p");desc.className="app-description";desc.textContent=g.description;
 const rating=document.createElement("div");rating.className="game-rating";rating.textContent=mine?"Твоя оценка: "+mine.rating+"/5":"Пока не оценена";
 const actions=document.createElement("div");actions.className="card-actions";const detail=document.createElement("button");detail.className="card-button";detail.textContent="Подробнее";detail.onclick=()=>openGameDetails(g.id);
 const store=document.createElement("a");store.className="card-button game-store";store.textContent="Магазин ↗";store.href=g.store;store.target="_blank";store.rel="noopener noreferrer";actions.append(detail,store);info.append(badges,title,desc,rating,actions);card.append(cover,info);root.append(card)});
 const select=document.getElementById("sort-filter");if(!select.querySelector('option[value="rating"]')){const o=document.createElement("option");o.value="rating";o.textContent="Сначала высокая моя оценка";select.append(o)}
}
function openGameDetails(id){
 const g=GAME_CATALOG.find(x=>x.id===id);if(!g)return;const mine=gameReviews()[id],root=document.getElementById("game-details");root.innerHTML="";
 const cover=document.createElement("img");cover.className="game-detail-cover";cover.src="https://cdn.akamai.steamstatic.com/steam/apps/"+g.steam+"/header.jpg";cover.alt="Обложка "+g.name;
 const title=document.createElement("h2");title.textContent=g.name;const desc=document.createElement("p");desc.className="game-detail-summary";desc.textContent=g.description;
 const facts=document.createElement("div");facts.className="game-facts";[g.price,g.genre,g.players].forEach(t=>{const s=document.createElement("span");s.textContent=t;facts.append(s)});
 const tags=document.createElement("p");tags.className="game-tags";tags.textContent="Особенности: "+g.tags.join(" • ");
 const heading=document.createElement("h3");heading.textContent="Твоя оценка";const stars=document.createElement("div");stars.className="rating-picker";let selected=mine?.rating||0;const btns=[];
 function paint(){btns.forEach((b,i)=>{b.textContent=i<selected?"★":"☆";b.classList.toggle("selected",i<selected)})}
 for(let i=1;i<=5;i++){const b=document.createElement("button");b.type="button";b.setAttribute("aria-label","Оценка "+i+" из 5");b.onclick=()=>{selected=i;paint()};btns.push(b);stars.append(b)}paint();
 const label=document.createElement("label");label.className="review-label";label.textContent="Твой отзыв (до 500 символов, хранится на этом ПК)";
 const review=document.createElement("textarea");review.maxLength=500;review.placeholder="Что думаешь об игре?";review.value=mine?.review||"";
 const save=document.createElement("button");save.className="primary-button";save.textContent="Сохранить оценку";save.onclick=()=>{if(!selected){toast("Выбери оценку от 1 до 5.",true);return}saveGameReview(id,selected,review.value.trim());toast("Оценка сохранена на этом ПК.");document.getElementById("game-dialog").close();renderGameCatalog()};
 const trailer=document.createElement("a");trailer.className="secondary-button";trailer.href="https://www.youtube.com/results?search_query="+encodeURIComponent(g.name+" official gameplay");trailer.target="_blank";trailer.rel="noopener noreferrer";trailer.textContent="Геймплей ↗";
 const store=document.createElement("a");store.className="primary-button";store.href=g.store;store.target="_blank";store.rel="noopener noreferrer";store.textContent="Страница игры ↗";
 root.append(cover,title,desc,facts,tags,heading,stars,label,review,save,trailer,store);document.getElementById("game-dialog").showModal();
}
document.addEventListener("DOMContentLoaded",()=>{const b=document.getElementById("game-dialog-close");if(b)b.onclick=()=>document.getElementById("game-dialog").close()});
