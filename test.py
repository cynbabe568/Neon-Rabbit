import threading,http.server
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 instagram='Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Instagram 335.0'
 for mobile,w,h,app in [(False,1280,800,False),(True,844,390,False),(True,390,844,False),(True,390,844,True)]:
  print('viewport',w,h,'Instagram' if app else 'normal')
  p=b.new_page(viewport=dict(width=w,height=h),has_touch=mobile,is_mobile=mobile,user_agent=instagram if app else None)
  errors=[]
  p.on('pageerror',lambda err:errors.append(str(err)))
  p.add_init_script('window.requestAnimationFrame=f=>window.frame=f')
  p.add_init_script('''for(const type of ['touchstart','touchend']){
   document.addEventListener(type,e=>{
    if(e.isTrusted && window.touches)touches.push([type,e.target.id,e.defaultPrevented])
   })
  }''')
  p.goto(f'http://127.0.0.1:{server.server_port}/')
  E=p.evaluate
  p.wait_for_function('!!window.frame',polling=50)
  def run(n):
   E('n=>{for(let i=0;i<n;i++)frame(last+16)}',n)
  def center(id):
   box=p.locator(id).bounding_box();return box['x']+box['width']/2,box['y']+box['height']/2
  def tap(id):
   point=center(id)
   if mobile:
    assert E('([x,y])=>document.elementFromPoint(x,y)?.id',point)==id[1:],id
    E('window.touches=[]')
    p.touchscreen.tap(*point)
    assert E('touches')==[[kind,id[1:],id in ('#left','#right','#jump')] for kind in ['touchstart','touchend']],id
   else:p.mouse.click(*point)
  def jump():
   if mobile:
    points=[dict(x=x,y=y,id=i) for i,(x,y) in enumerate([center('#right'),center('#jump')])]
    session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=points))
    session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    right()
   else:p.keyboard.press('Space')
  def right():
   if mobile:
    box=p.locator('#right').bounding_box()
    session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=box['x']+10,y=box['y']+10,id=0)]))
   else:p.keyboard.down('ArrowRight')
  session=p.context.new_cdp_session(p)
  assert E("lang==='zh' && document.title==='霓虹兔 · 霓虹车城'")
  if mobile:
   p.wait_for_function('ready',polling=25)
   run(1)
   print('start',w,center('#go'),E("""()=>['main','section','canvas','article','#go','header','nav','footer'].map(sel=>{
    const s=getComputedStyle(document.querySelector(sel))
    return [sel,s.display,s.pointerEvents,s.zIndex]
   })"""))
   if w>h:p.screenshot(path='../landscape-start.png')
   if app:p.screenshot(path='../instagram-start.png')
   assert p.inner_text('#orientation')==('横屏' if E('portrait') else '竖屏')
   tap('#go');run(2)
   assert E("state==='play' && t>0")
   p.reload()
   p.wait_for_function('ready',polling=25)
   # Deliver width and height separately before Start, as during a staged rotation.
   for width,height in [(h,w),(w,h)]:
    p.set_viewport_size(dict(width=width,height=width))
    p.wait_for_function('w=>layoutWidth===w',arg=width,polling=25)
    p.set_viewport_size(dict(width=width,height=height))
    p.wait_for_function('h=>shell.getBoundingClientRect().height===h',arg=height,polling=25,timeout=2000)
    assert E('portrait')==(width<height and not app)
    assert E('([x,y])=>document.elementFromPoint(x,y)?.id',center('#go'))=='go'
   tap('#orientation')
   assert E("state==='title'")
   tap('#orientation')
   tap('#go');run(2)
   assert E("state==='play' && t>0")
   p.reload()
   p.wait_for_function('ready',polling=25)
  tap('#en')
  assert E("document.title==='Neon Rabbit · Neon Car City' && document.querySelector('h1').textContent==='Neon Rabbit'")
  E("localStorage.neonRabbitBest='invalid'")
  p.reload()
  p.wait_for_function('ready',polling=50)
  assert E("lang==='en' && best===0")
  if not mobile:tap('#zh')
  run(1);tap('#go');run(1)
  assert E("state==='play'")
  tap('#zh' if mobile else '#en')
  assert E("state==='play' && t>0")
  tap('#en' if mobile else '#zh')
  if not mobile:
   for button in ['#sound','#restart','#pause','#pause']:
    p.locator(button).focus()
    tap(button)
    assert E("document.activeElement.tagName!=='BUTTON'")
    before=E('[state,mute]')
    p.keyboard.press('Space')
    assert E('[state,mute]')==before
   tap('#restart')
  p.screenshot(path='../instagram.png' if app else '../play%d.png'%w)
  boxes={sel:p.locator(sel).bounding_box() for sel in
         ['main','canvas','#left','#right','#jump','#pause','#restart','#zh','#en','#sound','#orientation']}
  print(w,boxes)
  if mobile:
   assert boxes['main']==dict(x=0,y=0,width=w,height=h)
   canvas=boxes['canvas']
   if w<h and not app:
    assert canvas['height']>=600 and canvas['width']==w
    assert boxes['#jump']['y']>=canvas['y']+canvas['height']
   else:
    assert canvas==boxes['main']
    assert E('viewWidth>1160 && viewHeight===540 && Math.abs(viewWidth/viewHeight-844/390)<.001')
   axis=1 if app else 0
   assert center('#left')[axis]<center('#right')[axis]<(h if app else w)/2<center('#jump')[axis]
   assert E("lang==='en'")
   tap('#zh');assert E("lang==='zh'")
   tap('#en');assert E("lang==='en'")
   for sel,box in boxes.items():
    assert 0<=box['x']<=w-box['width'] and 0<=box['y']<=h-box['height']
    if sel.startswith('#'):
     assert E('([x,y])=>document.elementFromPoint(x,y).id',center(sel))==sel[1:]
   # Advance frames while the finger is down, since movement is continuous.
   for sel,direction in [('#left',-1),('#right',1)]:
    start=E('x')
    cx,cy=center(sel)
    session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=cx,y=cy)]))
    run(6)
    session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    print(sel,start,E('x'))
    assert direction*(E('x')-start)>0
   start=E('y')
   tap('#jump');run(6)
   print('jump',start,E('y'))
   assert E('jumps===1') and E('y')<start
   tap('#restart');assert E('x===70 && jumps===0');run(1)
   # Record layout at every touch boundary, simulated frame and resize.
   E("""()=>{
    window.samples=[]
    window.measure=()=>[...['main','canvas'].flatMap(sel=>{
     const {x,y,width,height}=document.querySelector(sel).getBoundingClientRect()
     return [x,y,width,height]
    }),visualViewport.scale,scrollX,scrollY]
    window.sample=()=>samples.push(measure())
    window.defaults=[]
    addEventListener('resize',sample)
    visualViewport.addEventListener('resize',sample)
    for(const type of ['touchstart','touchend'])document.addEventListener(type,e=>{
     defaults.push(e.defaultPrevented);sample()
    })
    window.tick=n=>{for(let i=0;i<n;i++){frame(last+16);sample()}}
    sample()
   }""")
   baseline=E('measure()')
   assert baseline[-3:]==[1,0,0]
   def stable(stage):
    assert E('base=>samples.every(row=>row.every((n,i)=>n===base[i]))',baseline)
    assert E('measure()')==baseline
    print(w,stage,E('samples.length'),E('measure()'))
   stable('before')
   for sel in ['#left','#right']:
    for _ in range(6):tap(sel)
   for pair in range(12):
    tap('#jump');E('tick(8)')
    tap('#jump');E('tick(2)')
    if pair==0:assert E('jumps===2')
    stable('jump pair '+str(pair+1))
   assert E('defaults.length===72 && defaults.every(Boolean)')
   E('tick(60)')
   assert E("state==='play' && jumps===0")
   stable('after repeated jumps')
   # Hold right without releasing while the second finger jumps.
   def finger(sel,id):
    cx,cy=center(sel)
    return dict(x=cx,y=cy,id=id)
   hold=finger('#right',0)
   def touch(kind,points):
    session.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=points))
   touch('touchStart',[hold])
   p.wait_for_timeout(850)  # Keep the contact down past the long-press threshold.
   E('tick(40)')
   for height in [h+60,h,h-40,h]:
    p.set_viewport_size(dict(width=w,height=height))
    p.wait_for_function('h=>visualViewport.height===h',arg=height,polling=25)
    E('tick(6)')
    stable('held at height '+str(height))
   assert E('380<x && x<420')
   touch('touchStart',[hold,finger('#jump',1)])
   E('tick(47)')
   touch('touchEnd',[])
   stable('after crossing')
   print('landing',E('[state,x,y,score,t]'))
   assert E("state==='play' && x>555 && y===380 && score>0")
   snapshot="JSON.stringify([state,x,y,v,jumps,hp,score,t,items,enemies])"
   def toggle_view():
    prior=E('portrait')
    saved=E(snapshot)
    tap('#orientation')
    assert E('portrait')!=prior and E(snapshot)==saved
    assert E('visualViewport.scale===1 && state==="play"')
    assert p.inner_text('#orientation')==('Portrait' if prior else 'Landscape')
    if prior:assert E('measure()')[4:8]==[0,0,w,h]
    else:assert E('viewWidth===500 && viewHeight>800')
    old=E('t');run(2);assert E('t')>old
   toggle_view()
   toggle_view()
   assert E('measure()')==baseline
   for width,height in [(h,w),(w,h)]*2:
    saved=E(snapshot)
    p.set_viewport_size(dict(width=width,height=height))
    p.wait_for_function('w=>layoutWidth===w',arg=width,polling=25)
    assert E(snapshot)==saved
    size=E('measure()');print('switch',size)
    assert size[:4]==[0,0,width,height] and size[-3:]==[1,0,0]
    if width>height or app:assert size[4:8]==[0,0,width,height]
    else:assert size[6]==390 and size[7]>=600
    old=E('t');run(2);assert E('t')>old
    for sel,direction in [('#left',-1),('#right',1)]:
     assert E('([x,y])=>document.elementFromPoint(x,y)?.id',center(sel))==sel[1:]
     start=E('x')
     touch('touchStart',[finger(sel,0)]);run(3);touch('touchEnd',[])
     assert (E('x')-start)*direction>0
    tap('#jump');run(3);assert E('jumps===1 && v<0')
    tap('#pause');assert E("state==='pause'")
    tap('#go');assert E("state==='play'")
    tap('#zh');assert E("lang==='zh'")
    tap('#en');assert E("lang==='en'")
    sound=E('mute')
    tap('#sound');assert E('mute')!=sound
    tap('#sound');assert E('mute')==sound
    tap('#restart');assert E("state==='play' && x===70 && t===0")
    touch('touchStart',[finger('#right',0)]);run(36);touch('touchEnd',[])
    assert E('score>0 && t>0')
    assert E('measure()')==size
   assert E('measure()')==baseline
   tap('#restart');run(1)
   reduced=h-96
   p.set_viewport_size(dict(width=w,height=reduced))
   p.wait_for_function("h=>document.querySelector('#jump').getBoundingClientRect().bottom<=h",arg=reduced,polling=25)
   for sel in ['#left','#right','#jump']:
    box=p.locator(sel).bounding_box()
    print('reduced',w,reduced,sel,box)
    assert 0<=box['y']<=reduced-box['height']
    assert E('([x,y])=>document.elementFromPoint(x,y).id',center(sel))==sel[1:]
    if sel=='#jump':
     tap(sel);run(4);assert E('jumps===1 && y<425')
    else:
     start=E('x')
     touch('touchStart',[finger(sel,0)]);run(4);touch('touchEnd',[])
     assert E('x')<start if sel=='#left' else E('x')>start
    assert E('measure()')==baseline
   p.set_viewport_size(dict(width=w,height=h))
   p.wait_for_function("h=>document.querySelector('#jump').getBoundingClientRect().bottom>h-24",arg=h,polling=25)
   tap('#restart');run(1)
  def check_record(value):
   assert E('Number(localStorage.neonRabbitBest)')==value
   assert p.locator('#info').is_visible()
   assert p.inner_text('#info').endswith(('High score ' if E("lang==='en'") else '最佳纪录 ')+str(value))
  def reload_record(value):
   p.reload()
   p.wait_for_function('ready',polling=50)
   assert E("state==='title' && score===0 && x===70 && t===0 && hp===1 && !items.some(o=>o.got)")
   check_record(value)
   tap('#go');run(1)
  right();run(64);jump();run(85)
  if mobile:session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
  else:p.keyboard.up('ArrowRight')
  assert E("state==='lost' && score>0")
  record=E('score')
  check_record(record)
  tap('#zh' if mobile else '#en');check_record(record)
  tap('#en' if mobile else '#zh');check_record(record)
  reload_record(record)
  tap('#sound');tap('#pause');assert E("state==='pause'")
  tap('#go');right();run(36);assert E('x>200&&score>0')
  jump();run(14);jump();run(4);assert E('jumps===2')
  run(75);print(w,E('[x,y,hp,score]'))
  assert E("state==='lost' && cause==='bot' && hp===0")
  assert p.inner_text('h1')==('Hit a Bot' if mobile else '撞到怪物')
  if not mobile:p.keyboard.up("ArrowRight")
  else:session.send("Input.dispatchTouchEvent",dict(type="touchEnd",touchPoints=[]))
  lower=E('score')
  assert 0<lower<record
  check_record(record)
  reload_record(record)
  print(w,'losses',record,lower,'stored after reload',E('localStorage.neonRabbitBest'))
  tap('#restart');assert E('hp===1&&score===0')
  assert E('''()=>{const labels=[],original=c.fillText
   c.fillText=s=>labels.push(s);draw();c.fillText=original
   return labels.join('').split('♥').length===2}''')
  right();run(110)
  assert E("state==='lost' && cause==='pit' && hp===0 && y>540")
  assert p.inner_text('h1')==('Fell into a Pit' if mobile else '掉进坑里')
  if mobile:session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
  else:p.keyboard.up('ArrowRight')
  tap('#go')
  for fly in [True,False]:
   assert E('''fly=>{
    const m=enemies.find(o=>o.fly===fly)
    x=m.x-12;y=m.y-43;v=200
    step(.008)
    return m.dead && v<0 && score===50 && hp===1 && state==='play'
   }''',fly)
   tap('#restart')
  right()
  # Drive a continuous run with jumps timed from the edge of each roof.
  print(E("""()=>{
   let prev=-1,second=0,route=[]
   for(let i=0;i<1500&&state==='play';i++){
    const save=pads.findLastIndex(([a])=>x>=a-9)
    let [a,b,w]=pads[save]
    if(!v&&[1,3,6,9].includes(save)&&x-a>125&&x-a<160)jump()
    if(save!==prev&&save<10&&x>=a+w-35&&y===b){
     prev=save;route.push([save,hp]);jump();second=[2,5,7,9].includes(save)?0:i+19
    }
    if(i===second&&second)jump()
    let before=[x,y,hp,save,v]
    if(i%12===0)draw();for(let k=0;k<2&&state==='play';k++)step(.008)
    if(hp!==before[2])route.push(before)
   }
   return [state,x,y,hp,score,route,items.filter(o=>o.box&&o.got).length]
  }"""))
  assert not errors,errors
  assert E("state==='win'&&hp===1&&best===score&&score===100+items.reduce((n,o)=>n+(o.got?(o.box?100:10):0),0)+50*enemies.filter(m=>m.dead).length&&items.filter(o=>o.box&&o.got).length===4")
  if mobile:session.send("Input.dispatchTouchEvent",dict(type="touchEnd",touchPoints=[]))
  check_record(E('score'))
  tap('#go');assert E("state==='play'&&x===70")
  p.close()

 for asset in ['city.png','sprites.png']:
  p=b.new_page()
  p.route('**/'+asset,lambda route:route.fulfill(body='invalid',content_type='image/png'))
  p.goto(f'http://127.0.0.1:{server.server_port}/')
  p.get_by_text('素材加载失败，请刷新').wait_for(timeout=3000)
  p.get_by_role('button',name='English').click()
  assert 'failed to load' in p.inner_text('#info')
  p.close()
 print('Asset failure checks passed')
