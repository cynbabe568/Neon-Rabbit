const $=s=>document.querySelector(s), c=$('canvas').getContext('2d')
const city=new Image(),sheet=new Image()
city.src='city.png'
sheet.src='sprites.png'
const cyan='#61fff9',gold='#ffce40', pink='#ff487a'
const pads=[[0,425,420],[555,380,420],[1210,330,300],[1680,420,510],[2450,355,320],[2920,285,245],[3330,405,510],[4090,345,320],[4580,420,330],[5150,335,420],[5720,410,520]]
const finish=6100,keys=new Set()
let x,y,v,jumps,face,move,hp,cause,t,score,items,enemies,rings,state='title',best=0,audio,mute=false
let lang='zh',ready=false,failed=false
function readBest(){
 try{
  const stored=Number(localStorage.neonRabbitBest)
  if(Number.isSafeInteger(stored)&&stored>=0)return stored
 }catch{}
 return 0
}
best=readBest()
try{
 if(localStorage.neonRabbitLang==='en')lang='en'
}catch{}
const tr=(zh,en)=>lang==='zh'?zh:en
function translate(){
 const name=tr('霓虹兔','Neon Rabbit'),cityName=tr('霓虹车城','Neon Car City')
 document.documentElement.lang=tr('zh-CN','en')
 document.title=name+' · '+cityName
 $('header b').textContent=name
 $('small').textContent='01　/　'+cityName
 for(const id of ['zh','en'])$('#'+id).setAttribute('aria-pressed',String(id===lang))
 $('#sound').textContent=mute?tr('声音关','Sound off'):tr('声音开','Sound on')
 $('#restart').textContent=tr('重开','Restart')
 $('#pause').textContent=state==='pause'?tr('继续','Resume'):tr('暂停','Pause')
 updateOrientationLabel()
 $('#jump').textContent=tr('跳跃 ×2','Jump ×2')
 const rule=tr('第一关只有一颗心，撞到怪物或掉进坑里立即失败。','Level 1 gives you one heart. Hit a bot or fall into a pit and it’s game over.')
 $('footer').textContent=rule+'\n'+tr('← → 或 A D 移动　·　空格 / W / ↑ 跳跃，再按二段跳　·　P 暂停　·　R 重开',
 '← → or A/D to move · Space / W / ↑ to jump, press again to double jump · P to pause · R to restart')
 $('h1').textContent=({pause:tr('暂停','Paused'),lost:cause==='pit'?tr('掉进坑里','Fell into a Pit'):tr('撞到怪物','Hit a Bot'),win:tr('通关成功','Level Complete')})[state]||name
 const record=tr('最佳纪录 ','High score ')+best
 $('#info').textContent=failed?tr('素材加载失败，请刷新','Game assets failed to load. Please refresh.'):
 state==='title'?rule+'\n'+tr('从上方踩怪可安全弹起。通关固定加 100 分。','Stomp bots from above to bounce safely. Finish for 100 bonus points.')+'\n'+record:
 (state==='lost'?tr('挑战失败　','Game Over　'):'')+[tr('得分 ','Score ')+score,tr('用时 ','Time ')+t.toFixed(1)+tr(' 秒',' s'),record].join('　')
 $('#go').disabled=!ready&&!failed
 $('#go').textContent=failed?tr('刷新','Refresh'):!ready?tr('加载中…','Loading…'):
 state==='title'?tr('开始游戏 ▶','Start Game ▶'):state==='pause'?tr('继续游戏','Resume'):tr('再来一次','Play Again')
 if(ready)draw()
}
for(const id of ['zh','en'])$('#'+id).onclick=()=>{
 lang=id
 try{localStorage.neonRabbitLang=id}catch{}
 translate()
}
for(const button of document.querySelectorAll('button'))button.addEventListener('click',()=>button.blur())
function beep(freq){
 if(!audio||mute)return
 const o=audio.createOscillator(),g=audio.createGain()
 o.frequency.value=freq
 o.frequency.exponentialRampToValueAtTime(freq*1.6,audio.currentTime+.11)
 g.gain.value=.06
 g.gain.exponentialRampToValueAtTime(.001,audio.currentTime+.16)
 o.connect(g).connect(audio.destination);o.start();o.stop(audio.currentTime+.17)
}
function reset(){
 x=pads[0][0]+70;y=pads[0][1];v=jumps=move=0;face=1
 t=score=0;hp=1;cause=null;items=[];rings=[];enemies=[]
 pads.forEach(([a,b,w],i)=>{
  if(i<10)for(let j=0;j<4;j++)items.push({x:a+w-160+j*60,y:b-48-j*j*7})
  if([1,3,6,9].includes(i))enemies.push({x:a+w*.57,y:b,fly:false})
  if([2,4,7,8].includes(i))enemies.push({x:a+w*.6,y:b-145,fly:true})
  if([1,3,6,10].includes(i))items.push({x:i===10?finish-105:a+w-65,y:b-20,box:true})
 })
}
reset()
function screen(s){
 state=s;keys.clear()
 $('article').hidden=s==='play'
 if(s==='win'||s==='lost'){
  best=Math.max(best,score,readBest())
  try{localStorage.neonRabbitBest=best}catch{}
 }
 translate()
}
function start(){
 if(!ready)return
 if(!audio&&window.AudioContext)audio=new AudioContext()
 audio?.resume()
 if(state!=='pause')reset()
 screen('play');beep(450)
}
function pause(){if(state==='play')screen('pause');else if(state==='pause')start()}
$('#go').onclick=()=>failed?location.reload():start()
$('#pause').onclick=pause
$('#restart').onclick=()=>{reset();start()}
$('#sound').onclick=()=>{mute=!mute;translate();beep(600)}
function jump(){
 if(state!=='play'||jumps>=2)return
 v=-610;jumps++;beep(320*jumps);rings.push({x,y,time:t,color:cyan})
}
onkeydown=e=>{
 if(['Space','ArrowUp','ArrowLeft','ArrowRight'].includes(e.code))e.preventDefault()
 if(e.repeat)return
 keys.add(e.code)
 if(['Space','KeyW','ArrowUp'].includes(e.code))state==='title'?start():jump()
 if(['Escape','KeyP'].includes(e.code))pause()
 if(e.code==='KeyR')$('#restart').click()
}
onkeyup=e=>keys.delete(e.code)
onblur=()=>{if(state==='play')pause()}
// Only the movement pad uses pointerdown. Preserve native clicks on menu buttons.
const shell=$('main')
for(const type of ['touchstart','touchend','dblclick','contextmenu']){
 $('nav').addEventListener(type,e=>e.preventDefault(),{passive:false})
}
for(const type of ['gesturestart','gesturechange','gestureend']){
 document.addEventListener(type,e=>e.preventDefault(),{passive:false})
}

// A rotation can report the new width before the new height. Never lock
// that intermediate measurement. Once settled, ignore toolbar height changes.
const mobile=matchMedia('(pointer:coarse),(any-pointer:coarse),(max-width:760px)')
const inApp=/Instagram|FBAN|FBAV|FB_IAB|MessengerForiOS|Line\/|MicroMessenger|TikTok/i.test(navigator.userAgent)
const mobileSizes=new Map()
let layoutWidth,layoutKey,lastHeight,pendingHeight,manualPortrait
let portrait=false,viewWidth=960,viewHeight=540
function updateOrientationLabel(){
 $('#orientation').textContent=portrait?tr('横屏','Landscape'):tr('竖屏','Portrait')
}
function layout(force=false){
 const width=innerWidth,height=innerHeight
 const upright=mobile.matches && width<height
 const key=width+':'+(mobile.matches?(upright?'portrait':'landscape'):'desktop')
 const widthFirst=width!==layoutWidth && height===lastHeight
 lastHeight=height
 if(!force && key===layoutKey && (pendingHeight==null || height===pendingHeight))return
 if(key!==layoutKey)manualPortrait=undefined
 layoutWidth=width
 layoutKey=key
 pendingHeight=null
 portrait=mobile.matches && (manualPortrait ?? (upright && !inApp))
 shell.classList.toggle('upright',portrait)
 shell.classList.toggle('clockwise',upright && !portrait)
 shell.classList.toggle('counterclockwise',!upright && portrait)
 shell.style.width=shell.style.height=shell.style.paddingBlock=''
 if(mobile.matches){
  let span=mobileSizes.get(key)
  if(!span){
   const small=parseFloat(getComputedStyle(shell).height)
   span=Math.min(height,small)
   if(widthFirst || width===height || small>height+1)pendingHeight=height
   else mobileSizes.set(key,span)
  }
  const rotated=upright!==portrait
  shell.style.width=(rotated?span:width)+'px'
  shell.style.height=(rotated?width:span)+'px'
  shell.style.setProperty('--span',span+'px')
  const style=getComputedStyle(shell)
  shell.style.paddingBlock=style.paddingTop+' '+style.paddingBottom
 }
 updateOrientationLabel()
 // Measure before the CSS transform. Expand wide cameras at constant world scale.
 const area=$('section')
 const ratio=area.clientWidth/area.clientHeight
 viewWidth=mobile.matches?Math.max(portrait?500:960,Math.round(540*ratio)):960
 viewHeight=mobile.matches?Math.max(540,Math.round(viewWidth/ratio)):540
 shell.style.setProperty('--hud',Math.ceil(70*area.clientHeight/viewHeight)+'px')
 c.canvas.width=viewWidth
 c.canvas.height=viewHeight
 if(ready)draw()
}
function positionPad(){
 const viewport=window.visualViewport
 const bottom=viewport?viewport.offsetTop+viewport.height:innerHeight
 const lift=mobile.matches?Math.max(0,shell.getBoundingClientRect().bottom-bottom):0
 const rotated=shell.classList.contains('clockwise') || shell.classList.contains('counterclockwise')
 shell.style.setProperty('--covered',lift+'px')
 $('nav').style.transform=lift && !rotated?'translateY(-'+lift+'px)':''
}
$('#orientation').onclick=()=>{
 manualPortrait=!portrait
 layout(true)
 positionPad()
}
function syncViewport(){
 layout()
 positionPad()
}
syncViewport()
addEventListener('resize',syncViewport)
addEventListener('orientationchange',syncViewport)
mobile.addEventListener('change',syncViewport)
window.visualViewport?.addEventListener('resize',syncViewport)
window.visualViewport?.addEventListener('scroll',positionPad)

for(const id of ['left','right','jump']){
 const b=$('#'+id)
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);if(id==='jump')jump();else keys.add(id)}
 b.onlostpointercapture=b.onpointercancel=b.onpointerup=()=>keys.delete(id)
}
function lose(reason){
 hp=0
 cause=reason
 beep(90)
 screen('lost')
}
function step(dt){
 t+=dt
 move=Number(keys.has('right')||keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('left')||keys.has('KeyA')||keys.has('ArrowLeft'))
 face=move||face
 x=Math.min(6200,Math.max(18,x+move*315*dt))
 const old=y
 v+=1620*dt;y+=v*dt
 pads.forEach(([a,b,w],i)=>{
  if(x>a-9&&x<a+w+9&&old<=b&&y>=b){
   y=b;v=jumps=0
  }
 })
 if(!jumps&&v>105)jumps=1
 if(y>540)return lose('pit')
 for(const o of items)if(!o.got&&Math.abs(x-o.x)<(o.box?39:28)&&Math.abs(y-29-o.y)<42){
  o.got=true;score+=o.box?100:10;beep(o.box?880:660);rings.push({...o,time:t,color:gold})
 }
 for(const m of enemies){
  m.p=m.x+55*Math.sin(2*t);m.q=m.y+(m.fly?24*Math.sin(3*t):0)
  if(m.dead||Math.abs(m.p-x)>32||y<m.q-42||y-54>m.q)continue
  if(v>0&&old<=m.q-30){
   score+=50;m.dead=true;v=-475;jumps=1;beep(230);rings.push({x,y,time:t,color:pink})
  }else return lose('bot')
 }
 if(x>=finish&&y===410){score+=100;beep(970);screen('win')}
}
function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function text(str,x,y,color='white',size=22){
 c.font='bold '+size+'px system-ui';c.fillStyle=color;c.fillText(str,x,y)
}
const frames=[[65,36,375,441],[555,78,415,359],[1075,35,375,370],[90,590,350,335],[545,580,450,350],[1090,620,380,265]]
function sprite(i,x,y,w,dir=1){
 const f=frames[i],h=w*f[3]/f[2]
 c.save();c.translate(x,y);c.scale(dir,1)
 c.drawImage(sheet,...f,-w/2,-h,w,h);c.restore()
}
function draw(){
 const cam=Math.max(portrait?-32:0,Math.min(6240-viewWidth,x-(portrait?105:270)))
 const offset=(viewHeight-540)*.63
 c.drawImage(city,-Math.max(0,cam)*.068,0,Math.max(1320*viewHeight/540,viewWidth+360),viewHeight)
 rect(0,0,viewWidth,viewHeight,'#0b064a44')
 c.save();c.translate(-cam,offset)
 for(const [a,b,w] of pads){
  if(a+w<cam||a>cam+viewWidth)continue
  rect(a+18,b, w-36,300,'#0b1027')
  for(let u=a+26;u<a+w-48;u+=55){
   rect(u,b+43,42,180,'#212346')
   rect(u+4,b+50,34,170,'#121532')
   for(let j=0;j<4;j++)rect(u+9,b+57+j*8,24,3,'#46436f')
  }
  rect(a,b,w,37,'#060926');rect(a,b,w,11,'#888bc3');rect(a,b,w,3,'#fff')
  for(let u=a+10;u<a+w-70;u+=85){
   rect(u,b+13,69,17,'#273858')
   c.shadowBlur=12;c.shadowColor=cyan;rect(u+6,b+18,57,6,cyan);c.shadowBlur=0
  }
 }
 c.shadowColor=cyan;c.shadowBlur=20
 rect(finish-40,270,80,140,'#46ffff66');rect(finish-43,270,6,140,cyan);rect(finish+37,270,6,140,cyan)
 text(tr('终点','Finish'),finish-40,260);c.shadowBlur=0
 for(const o of items){
  if(o.got||o.x<cam-40||o.x>cam+viewWidth+40)continue
  if(o.box){sprite(5,o.x,o.y+20,65);continue}
  c.save();c.translate(o.x,o.y+4*Math.sin(4*t+o.x));c.rotate(.26)
  c.shadowBlur=14;c.shadowColor='#ff9500'
  c.beginPath();c.moveTo(0,-16);c.lineTo(10,0);c.lineTo(0,16);c.lineTo(-10,0);c.closePath()
  c.fillStyle=gold;c.fill();c.strokeStyle='white';c.lineWidth=2;c.stroke();rect(-2,-8,3,14,'#fff');c.restore()
 }
 for(const m of enemies)if(!m.dead)sprite(m.fly?4:3,m.p??m.x,m.q??m.y,m.fly?68:52)
 rings=rings.filter(r=>t-r.time<.32)
 for(const r of rings){
  c.globalAlpha=1-(t-r.time)*3;c.strokeStyle=r.color;c.lineWidth=4;c.beginPath()
  c.ellipse(r.x,r.y,15+(t-r.time)*110,8,0,0,7);c.stroke()
 }
 sprite(v?2:move?1:0,x-face*10,y-(move&&!v?Math.abs(Math.sin(20*t))*5:0),v?72:move?80:62,face)
 c.restore()
 if(portrait){
  rect(10,12,viewWidth-20,86,'#070e32e8')
  rect(10,98,(viewWidth-20)*x/finish,4,cyan)
 }
 function label(str,col,row,desktopX,color){
  if(portrait)text(str,24+col*(viewWidth-20)/3,46+row*36,color,18)
  else text(str,desktopX+(viewWidth-960)/2,50,color,19)
 }
 if(!portrait)rect(20+(viewWidth-960)/2,16,920,52,'#070e32e8')
 label(tr('生命 ','Life ')+'♥'.repeat(hp),0,0,30,pink)
 label(tr('水晶 ','Crystals ')+items.filter(o=>!o.box&&o.got).length+'/40',1,0,173,gold)
 label(tr('宝箱 ','Chests ')+items.filter(o=>o.box&&o.got).length+'/4',2,0,338,gold)
 label(tr('得分 ','Score ')+score,0,1,480,'white')
 label(tr('时间 ','Time ')+t.toFixed(1)+tr(' 秒',' s'),1,1,620,'white')
 label(tr('跳跃 ','Jumps ')+'●'.repeat(2-jumps)+'○'.repeat(jumps),2,1,790,cyan)
 if(!portrait)rect(20+(viewWidth-960)/2,68,920*x/finish,4,cyan)
 if(x<370&&state==='play'&&(!portrait||offset>100)){rect(60,170,375,45,'#0c1334ed');text(tr('空中再跳一次，跨过屋顶 →','Jump again in midair to cross →'),75,200,cyan,20)}
}
let last=0
function loop(now){
 let dt=Math.min(.08,(now-last)/1000);last=now
 while(dt>0&&state==='play'){step(Math.min(dt,1/120));dt-=1/120}
 draw();requestAnimationFrame(loop)
}
translate()
Promise.all([city.decode(),sheet.decode()]).then(()=>{
 ready=true
 translate()
 requestAnimationFrame(loop)
},()=>{
 failed=true
 translate()
})
