"""Parameterized cuboid character rig with editable facial and limb tracks."""
import math
from mathutils import Vector
from core import box, empty, cylinder, text, key

PALETTES = {
 'boy':dict(skin='#e4bb83',hair='#624029',shirt='#edbf32',pants='#2477c6',eyes='#282824',scale=.88),
 'boy2':dict(skin='#e9c18b',hair='#72442b',shirt='#f4cb38',pants='#267ed0',eyes='#2a2623',scale=.88,spiky=True),
 'pajamas':dict(skin='#e9c18b',hair='#72442b',shirt='#7fbbc9',pants='#85bdcd',eyes='#2a2623',scale=.88,spiky=True),
 'mother':dict(skin='#efd2a2',hair='#42281d',shirt='#e762a1',pants='#8652bd',eyes='#496349',long=True,scale=1),
 'nightmother':dict(skin='#efd2a2',hair='#42281d',shirt='#f0c0d2',pants='#e5b3c9',eyes='#496349',long=True,scale=1),
 'father':dict(skin='#ddb080',hair='#32251e',shirt='#46a5c3',pants='#465263',eyes='#2d302a',mustache=True,scale=1),
 'grandpa':dict(skin='#d6bb91',hair='#ddddc3',shirt='#42a873',pants='#6b6051',eyes='#414a3f',old=True,scale=.98),
 'grandma':dict(skin='#d5bb98',hair='#c7c2b4',shirt='#8653c3',pants='#494857',eyes='#383b32',old=True,glasses=True,scale=.92),
 'teacher':dict(skin='#efd3ab',hair='#ac3d26',shirt='#3fb18c',pants='#7352a9',eyes='#36535e',long=True,glasses=True,bangs=True,scale=1),
 'realtor':dict(skin='#dfb589',hair='#332724',shirt='#2653b4',pants='#294593',eyes='#272629',tie=True,hat=True,scale=1),
 'orange':dict(skin='#e3bd86',hair='#2e2925',shirt='#ef9e39',pants='#55545a',eyes='#272a26',scale=1),
 'phone':dict(skin='#dfb790',hair='#62432c',shirt='#89bbdb',pants='#8fb8cf',eyes='#33332a',scale=1),
 'friend':dict(skin='#e1bb87',hair='#262420',shirt='#df6961',pants='#465359',eyes='#292b27',scale=.96,spiky=True),
 'driver':dict(skin='#dcb486',hair='#393128',shirt='#d7b93c',pants='#425455',eyes='#272c24',scale=1),
 'shadow':dict(skin='#12121b',hair='#14131e',shirt='#10101a',pants='#11111b',eyes='#15151e',scale=1.35,monster=True),
}


def remote(parent,pos=(0,-.05,-.1),rotation=(0,0,0)):
    root=empty('Remote',pos,parent)
    root.rotation_euler=rotation
    box('Remote body',(0,0,0),(.22,.46,.065),'#222d3c',root,bevel=.015)
    box('Mute orange button',(0,-.12,.039),(.16,.10,.016),'#ff7227',root,bevel=.005)
    text('Mute cross','×',(0,-.12,.051),.12,'#ffffff',root,rotation=(0,0,0))
    cylinder('Navigation',(0,.02,.038),.065,.012,'#586b80',root,vertices=16)
    for x in [-.055,0,.055]:
        for y in [.12,.18]:
            box('Remote key',(x,y,.039),(.034,.032,.013),'#74818d',root,bevel=.004)
    return root


class Actor:
    def __init__(self,spec,defaults=None):
        self.spec=spec
        self.kind=spec['kind']
        self.p=PALETTES[self.kind]
        p=self.p
        d=defaults or {}
        self.seated=spec.get('seated',d.get('seated',False))
        self.lines=spec.get('lines',d.get('lines',0))
        self.lying=spec.get('lying',False)
        self.root=empty(self.kind+' root',(spec.get('x',0),spec.get('y',0),spec.get('z',0)))
        self.base=Vector(self.root.location)
        self.root.scale=(p['scale'],)*3
        self.heading=spec.get('heading',0)
        self.body=empty('Torso pivot',(0,0,.98),self.root)
        box('Shirt',(0,0,.46),(.79,.45,.9),p['shirt'],self.body,bevel=.008)
        box('Hem',(0,0,.025),(.81,.46,.08),p['shirt'],self.body)
        box('Collar',(0,-.238,.88),(.25,.025,.08),'#f5e8cf',self.body)
        if p.get('tie'):
            box('White shirt',(0,-.24,.48),(.19,.025,.68),'#f4eee0',self.body)
            box('Red tie',(0,-.26,.53),(.08,.02,.59),'#d74938',self.body)
            box('Badge',(.24,-.24,.62),(.11,.02,.11),'#e6c36c',self.body)
        self.head=empty('Head pivot',(0,0,1.57),self.body)
        box('Head',(0,0,0),(1.03,.85,1.16),p['skin'],self.head,bevel=.009)
        box('Hair cap',(0,.02,.57),(1.07,.90,.16),p['hair'],self.head,bevel=.005)
        box('Hair back',(0,.40,.14),(1.07,.12,.91),p['hair'],self.head)
        for side in [-1,1]:
            box('Sideburn',(side*.49,.005,.24),(.12,.84,.56),p['hair'],self.head)
            box('Ear',(side*.54,-.02,-.08),(.13,.20,.24),p['skin'],self.head)
        if p.get('long'):
            for side in [-1,1]:
                box('Long hair',(side*.48,.11,-.42),(.20,.65,1.42),p['hair'],self.head,bevel=.007)
        if p.get('spiky'):
            for i,(x,z) in enumerate([(-.36,.68),(-.1,.72),(.17,.68),(.38,.7)]):
                ob=box('Hair tuft',(x,-.05,z),(.26,.58,.22),p['hair'],self.head)
                ob.rotation_euler[1]=(-1 if i%2 else 1)*.24
        if p.get('bangs'):
            for x in [-.34,0,.34]:
                box('Fringe',(x,-.45,.35),(.32,.09,.43),p['hair'],self.head)
        if p.get('hat'):
            box('Beanie',(0,0,.67),(1.11,.95,.24),'#ed8b32',self.head)
            box('Beanie band',(0,-.455,.51),(1.12,.045,.14),'#e78827',self.head)
        self.eyes=[];self.brows=[];self.pupils=[]
        for side in [-1,1]:
            eye=box('Eye white',(side*.245,-.429,-.04),(.25,.006,.235),'#fff3d7',self.head)
            pupil=box('Pupil',(side*.245,-.434,-.04),(.103,.004,.139),p['eyes'],self.head)
            brow=box('Brow',(side*.25,-.432,.18),(.34,.008,.060),p['hair'],self.head)
            self.eyes.append(eye);self.pupils.append(pupil);self.brows.append(brow)
            if spec.get('tired',d.get('tired',False)):
                box('Tired eye',(side*.245,-.449,-.19),(.26,.018,.055),'#b67d92',self.head)
        box('Nose',(0,-.482,-.23),(.135,.13,.16),p['skin'],self.head,bevel=.004)
        self.lip=box('Lip',(0,-.430,-.417),(.46,.009,.145),'#99504c' if p.get('long') else '#805140',self.head)
        self.mouth=box('Mouth',(0,-.436,-.411),(.38,.006,.084),'#271d20',self.head)
        self.teeth=box('Teeth',(0,-.441,-.386),(.33,.004,.027),'#fff5df',self.head)
        if p.get('mustache'):
            box('Mustache',(0,-.457,-.316),(.38,.025,.065),p['hair'],self.head)
        if p.get('old') and self.kind=='grandpa':
            box('White mustache',(0,-.46,-.32),(.47,.027,.075),'#e1dfc8',self.head)
        if p.get('glasses'):
            for side in [-1,1]:
                for z in [-.17,.12]:
                    box('Glasses horizontal',(side*.25,-.49,z),(.37,.034,.035),'#292c35',self.head)
                for x in [side*.25-.17,side*.25+.17]:
                    box('Glasses vertical',(x,-.49,-.025),(.035,.034,.29),'#292c35',self.head)
            box('Glasses bridge',(0,-.49,.04),(.14,.035,.035),'#292c35',self.head)
        self.marks=[]
        count=max(self.lines,2 if d.get('line_reveal') is not None else 0)
        if count:
            for i in range(count):
                if count<=8:
                    x=(i-(count-1)/2)*(.10 if count<=3 else .14);z=.36;h=.27;w=.065 if count<=3 else .03
                else:
                    x=-.43+(i%24)*.0374;z=.35+(i//24)*.076;h=.067;w=.020
                ob=box('Lie mark',(x,-.457,z),(w,.035,h),'#ef3037',self.head,bevel=min(.018,w*.25),emission=.08)
                self.marks.append(ob)
        self.tear=None
        if d.get('tear') or spec.get('tear'):
            self.tear=box('Tear',(.26,-.475,-.23),(.055,.025,.12),'#71c9ee',self.head,bevel=.02,emission=.15)
        self.arms=[];self.elbows=[];self.hands=[];self.hips=[];self.knees=[];self.feet=[]
        for side in [-1,1]:
            shoulder=empty('Shoulder',(side*.535,0,.87),self.body)
            box('Upper sleeve',(0,0,-.23),(.29,.37,.47),p['shirt'],shoulder,bevel=.007)
            elbow=empty('Elbow',(0,0,-.45),shoulder)
            box('Forearm',(0,0,-.19),(.27,.32,.39),p['skin'] if self.kind not in ['pajamas','nightmother','phone'] else p['shirt'],elbow,bevel=.006)
            hand=empty('Wrist',(0,0,-.43),elbow)
            box('Hand',(0,0,0),(.285,.31,.24),p['skin'],hand,bevel=.007)
            hip=empty('Hip',(side*.205,0,.98),self.root)
            box('Upper trouser',(0,0,-.21),(.34,.40,.43),p['pants'],hip,bevel=.006)
            knee=empty('Knee',(0,0,-.42),hip)
            box('Lower trouser',(0,0,-.20),(.33,.39,.41),p['pants'],knee,bevel=.005)
            foot=empty('Ankle',(0,0,-.40),knee)
            box('Shoe',(0,-.085,-.055),(.35,.52,.16),'#f2e8d4' if self.kind in ['boy','boy2','pajamas'] else '#333646',foot,bevel=.008)
            self.arms.append(shoulder);self.elbows.append(elbow);self.hands.append(hand)
            self.hips.append(hip);self.knees.append(knee);self.feet.append(foot)
        self.remote=None
        if spec.get('remote',d.get('remote',False)) or d.get('action') in ['phone','take_remote','give_remote','inspect_remote']:
            self.remote=remote(self.hands[0],(0,-.08,-.03),rotation=(math.pi/2,0,0))
        self.mute=None
        if spec.get('mute',d.get('mute',False)):
            self.mute=empty('Mute badge',(0,0,3.45),self.root)
            cylinder('Mute disk',(0,0,0),.21,.035,'#db474a',self.mute,rotation=(math.pi/2,0,0),emission=.2)
            text('Mute glyph','×',(0,-.027,0),.31,'#ffffff',self.mute)
        if p.get('monster'):
            for obj in [*self.eyes,*self.pupils,*self.brows,self.mouth,self.lip,self.teeth]:
                obj.hide_render=True
            self.head.scale=(.75,.8,.9)
            self.body.scale=(.72,.72,1.16)
        self.animated=[self.root,self.body,self.head,*self.arms,*self.elbows,*self.hips,*self.knees,*self.feet,*self.eyes,*self.pupils,*self.brows,self.mouth,self.lip,self.teeth,*self.marks]
        if self.tear:self.animated.append(self.tear)

    def leg_ik(self,index,hipz,y,anklez):
        a,b=.42,.40
        d=min(a+b-.002,max(.05,math.hypot(y,anklez-hipz)))
        hip=math.atan2(y,hipz-anklez)-math.acos(max(-1,min(1,(a*a+d*d-b*b)/(2*a*d))))
        knee=math.pi-math.acos(max(-1,min(1,(a*a+b*b-d*d)/(2*a*b))))
        self.hips[index].rotation_euler[0]=hip
        self.knees[index].rotation_euler[0]=knee
        self.feet[index].rotation_euler[0]=-hip-knee

    def pose(self,t,action='talk',mouth=0,mood=None,phase=0,defaults=None,partner=False):
        d=defaults or {}
        self.root.location=self.base
        self.root.rotation_euler=(0,0,self.heading)
        self.root.scale=(self.p['scale'],)*3
        hipz=.58 if self.seated else .98
        self.body.location=(0,0,hipz)
        self.body.rotation_euler=(0,math.sin(t*1.2+phase)*.012,0)
        self.head.rotation_euler=(.015*math.sin(t*1.6+phase),.015*math.sin(t*.9),.025*math.sin(t*1.4+phase))
        for i in range(2):
            self.arms[i].rotation_euler=(0,(-1 if i==0 else 1)*-.05,(-1 if i==0 else 1)*.04)
            self.elbows[i].rotation_euler=(0,0,0)
            self.hips[i].location.z=hipz
            self.hips[i].rotation_euler=(0,0,0)
            self.knees[i].rotation_euler=(0,0,0)
            self.feet[i].rotation_euler=(0,0,0)
            if self.seated:
                self.hips[i].rotation_euler[0]=-math.pi/2
                self.knees[i].rotation_euler[0]=math.pi/2
            else:
                self.leg_ik(i,hipz,0,.15)
        emotion=mood or action
        brows=0
        if emotion in ['worried','sad','cry','nervous','relieved','shocked','confused']:
            brows=.27
        if emotion in ['determined','deny','question','block','uncanny_smile']:
            brows=-.19
        blink = 0.07 if (t+1.2+phase*2.7)%3.8 < .115 else 1
        for i,side in enumerate([-1,1]):
            self.brows[i].rotation_euler[1]=side*brows
            self.eyes[i].scale.z=blink
            self.pupils[i].scale.z=blink
            self.pupils[i].location.x=side*.245+.015*math.sin(t*.7+phase)
        self.mouth.scale=(1,1,.35+mouth*1.55)
        self.lip.scale=(1,1,.52+mouth*1.05)
        self.teeth.scale.z=.1 if mouth<.1 else 1
        self.teeth.location.z=-.411+(.35+mouth*1.55)*.034
        if action in ['smile','uncanny_smile','relieved']:
            self.mouth.scale.x=1.12
            self.teeth.scale.z=1
        if action in ['gesture','talk','question','determined','call','wave','panic']:
            pulse=.5+.5*math.sin(t*2.6+phase)
            self.arms[0].rotation_euler[0]=-.25-.30*pulse
            self.arms[0].rotation_euler[1]=-.25
            self.elbows[0].rotation_euler[0]=-.30-.25*pulse
            self.arms[1].rotation_euler[0]=-.15-.18*(1-pulse)
            if action in ['panic','wave']:
                self.arms[1].rotation_euler[0]=-1.6-.25*pulse
        if action in ['rub','phone']:
            self.arms[0].rotation_euler=(-.65,-.6,-.2)
            self.elbows[0].rotation_euler[0]=-1.9+.1*math.sin(t*6)
            self.head.rotation_euler[1]=-.09
        if self.remote and action not in ['phone']:
            self.arms[0].rotation_euler[0]=-.85
            self.elbows[0].rotation_euler[0]=-.65
        if action in ['read','write','eat','inspect_remote']:
            self.head.rotation_euler[0]=.18
            for i in range(2):
                self.arms[i].rotation_euler[0]=-.8
                self.elbows[i].rotation_euler[0]=-.35-.06*math.sin(t*2+i)
        if action in ['shrug','deny','nervous']:
            pulse=.5-.5*math.cos(min(t/1.4,1)*math.tau)
            for i,side in enumerate([-1,1]):
                self.arms[i].rotation_euler[1]=side*.28*pulse
                self.arms[i].rotation_euler[0]=-.25*pulse
                self.elbows[i].rotation_euler[0]=-.6*pulse
            self.head.rotation_euler[1]=.12*math.sin(t*2)
        if action in ['walk','run','descend','crawl']:
            running=action in ['run','descend']
            speed=1.4 if running else .55
            freq=2.0 if running else 1.15
            stance=.48 if running else .64
            self.root.rotation_euler[2]=math.pi/2
            self.root.location.x=self.base.x+speed*t
            if action=='descend':
                self.root.location.z=max(0,1.1-t*.8)
            if action=='crawl':
                hipz=.37
                self.body.location.z=hipz
                self.body.rotation_euler[0]=1.28
                self.head.rotation_euler[0]=-1.25
            for i in range(2):
                self.hips[i].location.z=hipz
                u=(t*freq+i*.5)%1
                stride=speed*stance/freq
                if u<stance:
                    fy=(u/stance-.5)*stride
                    fz=.15
                else:
                    v=(u-stance)/(1-stance)
                    fy=(.5-v)*stride
                    fz=.15+(.25 if running else .13)*math.sin(math.pi*v)
                self.leg_ik(i,hipz,fy,fz)
                self.arms[i].rotation_euler[0]=(.7 if running else .3)*math.sin(t*freq*math.tau+i*math.pi)
                self.elbows[i].rotation_euler[0]=-.75 if running else -.16
        if action=='block':
            self.root.location.x=self.base.x+min(t*.6,.9)
            self.arms[0].rotation_euler[1]=-.35
            self.arms[1].rotation_euler[1]=.35
            self.head.rotation_euler[2]=-.15
        if action=='cheer':
            for i in range(2):
                self.arms[i].rotation_euler[0]=-2.5+.14*math.sin(t*4+i)
                self.elbows[i].rotation_euler[0]=-.35
        if action in ['hug','give_note','give_remote','press_remote','hold_hand','silence']:
            sign=1 if partner else -1
            self.arms[1 if not partner else 0].rotation_euler=(-.68,sign*.85,0)
            self.elbows[1 if not partner else 0].rotation_euler[0]=-.45
            self.head.rotation_euler[2]=sign*-.1
            if action=='hug':
                self.arms[0].rotation_euler=(-1.15,-.5,0)
                self.arms[1].rotation_euler=(-1.15,.5,0)
                self.elbows[0].rotation_euler[0]=-.4
                self.elbows[1].rotation_euler[0]=-.4
        if action=='cry':
            for i,side in enumerate([-1,1]):
                self.arms[i].rotation_euler=(-.9,side*.5,0)
                self.elbows[i].rotation_euler[0]=-1.65
        if action in ['lock','knock','reach']:
            self.arms[0].rotation_euler[0]=-1.3-.1*math.sin(t*8)
            self.elbows[0].rotation_euler[0]=-.25
            self.root.rotation_euler[2]=self.heading if self.heading else .7
        if action in ['grow']:
            growth=1+min(t/3,1)*.16
            self.root.scale=tuple(self.p['scale']*growth for _ in range(3))
        if self.lying or action in ['wake','sit_up']:
            self.root.location=(self.base.x,-1.05,.88)
            angle=-math.pi/2
            if action=='sit_up':angle+=min(t/1.3,1)*.75
            self.root.rotation_euler=(angle,0,0)
            self.body.rotation_euler=(0,0,0)
            for i in range(2):
                self.hips[i].rotation_euler=(0,0,0)
                self.knees[i].rotation_euler=(0,0,0)
                self.feet[i].rotation_euler=(0,0,0)
        reveal=d.get('line_reveal')
        for i,mark in enumerate(self.marks):
            visible=i<self.lines
            if reveal is not None and i==self.lines:
                visible=t>=reveal
            mark.scale=(1,1,1) if visible else (.001,.001,.001)
        if self.tear:
            self.tear.location.z=-.17-.11*((t*.6)%1)

    def bake(self,frame):
        for obj in self.animated:
            key(obj,frame)

    def reach(self,index,target_world):
        """Two rigid links, reaching the world-space shared prop/hand target."""
        target=self.body.matrix_world.inverted() @ Vector(target_world)
        shoulder=self.arms[index]
        origin=Vector(shoulder.location)
        v=target-origin
        length=min(.878,max(.025,v.length))
        direction=v.normalized()
        a=(.45**2-.43**2+length**2)/(2*length)
        height=math.sqrt(max(0,.45**2-a*a))
        bend=Vector((0,-1,0))
        bend-=direction*bend.dot(direction)
        if bend.length<.001:bend=Vector((1,0,0))
        bend.normalize()
        elbow=origin+direction*a+bend*height
        rotation=(elbow-origin).to_track_quat('-Z','Y')
        shoulder.rotation_euler=rotation.to_euler()
        lower=rotation.inverted() @ (target-elbow)
        self.elbows[index].rotation_euler=lower.to_track_quat('-Z','Y').to_euler()

    def head_world(self):
        return self.root.matrix_world @ self.body.matrix_local @ self.head.matrix_local @ Vector((0,0,0))


class ShadowActor:
    """A separate silhouette design, not a recolored human face."""
    def __init__(self,spec,defaults=None):
        self.spec=spec;self.kind='shadow';self.p={'scale':1.18};self.seated=False
        self.root=empty('Shadow entity',(spec.get('x',0),spec.get('y',0),0));self.base=Vector(self.root.location)
        self.root.scale=(1.18,)*3
        self.body=empty('Shadow body',(0,0,0),self.root)
        box('Silent torso',(0,0,2.01),(.68,.36,1.23),'#10111c',self.body)
        self.head=empty('Faceless head',(0,0,2.99),self.body)
        box('Silent head',(0,0,0),(.63,.53,.65),'#11121c',self.head)
        self.arms=[]
        for side in [-1,1]:
            arm=empty('Long arm',(side*.46,0,2.52),self.body)
            box('Arm',(0,0,-.62),(.19,.25,1.26),'#11131d',arm)
            self.arms.append(arm)
            box('Long leg',(side*.19,0,.68),(.24,.27,1.36),'#11131d',self.body)
        self.remote=None;self.animated=[self.root,self.head,*self.arms]

    def pose(self,t,action='still',mouth=0,mood=None,phase=0,defaults=None,partner=False):
        self.root.location=self.base
        self.root.rotation_euler=(0,0,0)
        size=1.18*(1+min(t/3,1)*.20 if action=='grow' else 1)
        self.root.scale=(size,)*3
        self.head.rotation_euler=(.04*math.sin(t*.6),.08*math.sin(t*.9),.035*math.sin(t*.5))
        for i,side in enumerate([-1,1]):self.arms[i].rotation_euler=(.03*math.sin(t+i),side*.04,0)
        if action in ['knock','reach']:
            self.root.rotation_euler[2]=math.pi
            self.arms[0].rotation_euler[0]=-1.35+.06*math.sin(t*7)

    def bake(self,frame):
        for obj in self.animated:key(obj,frame)

    def head_world(self):
        return self.root.matrix_world @ self.head.location
