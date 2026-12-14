const get=id=>document.getElementById(id)
const scenes=[
 ['A watchmaker lays a stopped watch on your counter. “One more minute with my sister,” he says. The watch will take a memory in payment.',{'Wind the watch':1,'Ask about the memory':2}],
 ['He hears her laugh for sixty seconds. When the hands stop, he asks whose laugh it was. In his palm, the watch is warm.',{'Begin again':0}],
 ['“Her laugh,” he says. “I can still hear it when the kettle whistles.” Behind you, the kettle begins to sing.',{'Pour two cups':3,'Wind the watch':1}],
 ['He stays until dawn, telling you every joke she ever loved. The watch never ticks. By morning, you know her laugh too.',{'Begin again':0}]
]
function tell(n){
 const [line,options]=scenes[n]
 get('story').textContent=line
 get('choices').replaceChildren(...Object.entries(options).map(([label,to])=>{
 const b=document.createElement('button')
 b.textContent=label
 b.onclick=()=>{tell(to);get('choices').firstChild.focus({preventScroll:true})}
 return b}))
}
tell(0)
get('filter').onclick=e=>{
 if(e.target.tagName!=='BUTTON')return
 for(const b of get('filter').children)b.setAttribute('aria-pressed',String(b===e.target))
 for(const a of document.querySelectorAll('article'))a.hidden=e.target.textContent!=='All'&&a.dataset.kind!==e.target.textContent
}
addEventListener('scroll',()=>get('depth').textContent=Math.round(4000*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight))+' m')
const c=document.querySelector('canvas'),ctx=c.getContext('2d')
function resize(){c.width=c.clientWidth;c.height=c.clientHeight}
resize();addEventListener('resize',resize)
let paused=matchMedia('(prefers-reduced-motion: reduce)').matches,t=0,burst=[]
const bubbles=Array.from({length:70},()=>[Math.random(),Math.random(),Math.random()*3+.7])
document.querySelector('header').onpointerdown=e=>{
 if(paused)return
 const r=c.getBoundingClientRect()
 for(let i=0;i<14;i++)burst.push([e.clientX-r.left,e.clientY-r.top,Math.random()*3-1.5,Math.random()*5+1])
}
function frame(){
 if(paused)return
 t+=.016
 const w=c.width,h=c.height
 ctx.clearRect(0,0,w,h)
 function bubble(x,y,r){
 ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.strokeStyle='#bbfaff88';ctx.stroke()
 }
 for(const [x,y,r] of bubbles)bubble(x*w+9*Math.sin(t+x*15),h-((y*h+t*r*7)%h),r)
 burst=burst.filter(b=>b[1]>0).slice(-150)
 for(const b of burst)bubble(b[0]+=b[2],b[1]-=2,b[3])
 for(let i=0;i<9;i++){
 ctx.save();ctx.translate((t*34+i*39)%(w+80)-40,h*.18+Math.sin(t+i*4)*21+i*3)
 ctx.fillStyle='#b0ecff99';ctx.beginPath();ctx.ellipse(0,0,8,2.7,0,0,7);ctx.moveTo(-6,0);ctx.lineTo(-12,-4);ctx.lineTo(-12,4);ctx.fill();ctx.restore()
 }
 requestAnimationFrame(frame)
}
function motion(){get('motion').textContent=paused?'Animate':'Pause';get('motion').setAttribute('aria-label',paused?'Animate water':'Pause water');if(!paused)frame()}
get('motion').onclick=()=>{paused=!paused;motion()}
motion()
