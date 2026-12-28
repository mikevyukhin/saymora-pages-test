(() => {
 const module = document.querySelector('.sm-listen-module');
 const audio = module?.querySelector('audio');
 const player = module?.querySelector('.sm-player');
 if(!player || !audio || !audio.canPlayType('audio/mp4')) return;
 const button = player.querySelector('button'), path = button.querySelector('path');
 const seek = player.querySelector('input'), time = player.querySelector('strong');
 const format = value => Math.floor(value/60)+':'+String(Math.floor(value%60)).padStart(2,'0');
 const fallback = () => {
   audio.controls=true; audio.hidden=false;
   player.hidden=true; module.querySelector('.tag').hidden=false;
 };
 let frame=0;
 function sync(){
   const duration=audio.duration, ready=Number.isFinite(duration)&&duration>0;
   const end=ready ? duration : Number(seek.max);
   const now=audio.ended ? end : audio.currentTime;
   const text=format(audio.ended ? Math.round(end) : now)+' / '+format(Math.round(end));
   if(time.textContent!==text)time.textContent=text;
   seek.disabled=!ready;
   if(ready)seek.max=duration;
   seek.value=now;
   seek.style.setProperty('--played',100*now/end+'%');
   seek.setAttribute('aria-valuetext',format(now)+' из '+format(Math.round(end)));
 }
 function animate(){
   sync();
   if(!audio.paused&&!audio.ended)frame=requestAnimationFrame(animate);
 }
 function state(){
   const playing=!audio.paused&&!audio.ended;
   button.setAttribute('aria-label',playing?'Пауза':'Воспроизвести фрагмент');
   button.setAttribute('aria-pressed',String(playing));
   path.setAttribute('d',playing?'M6 5h4v14H6zM14 5h4v14h-4z':'M8 5l11 7-11 7z');
   cancelAnimationFrame(frame);
   animate();
 }
 button.addEventListener('click',async()=>{
   if(!audio.paused){audio.pause();return}
   if(audio.ended)audio.currentTime=0;
   try{await audio.play()}catch(e){if(e.name!=='AbortError')fallback()}
 });
 seek.addEventListener('input',()=>{audio.currentTime=Number(seek.value);sync()});
 seek.addEventListener('keydown',e=>{
   if(e.key.startsWith('Arrow')){
     e.preventDefault();
     audio.currentTime=Math.min(audio.duration,Math.max(0,audio.currentTime+(['ArrowRight','ArrowUp'].includes(e.key)?1:-1)));
     sync();
   }
 });
 for(const event of ['play','pause','ended'])audio.addEventListener(event,state);
 for(const event of ['loadedmetadata','durationchange','seeked','timeupdate'])audio.addEventListener(event,sync);
 audio.addEventListener('error',fallback);
 if(audio.error)return;
 state();
 audio.hidden=true; module.querySelector('.tag').hidden=true;
 player.hidden=false;
 audio.preload='metadata';
})();
