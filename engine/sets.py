"""Reusable furnished block-world sets. Geometry stays editable in each blend file."""
import math
import random
from core import box, empty, cylinder, text, light


def tile_floor(width=8,depth=8,origin=(0,0),size=.7,colors=('#ddd9c9','#eee9dc')):
    for i in range(math.ceil(width/size)):
        for j in range(math.ceil(depth/size)):
            box('Floor tile',(origin[0]-width/2+(i+.5)*size,origin[1]-depth/2+(j+.5)*size,-.045),(size-.012,size-.012,.09),colors[(i+j)%len(colors)])


def chair(x,y,color='#c77d43'):
    for dx in [-.28,.28]:
        for dy in [-.27,.27]:
            box('Chair leg',(x+dx,y+dy,.27),(.075,.075,.54),'#90562e')
    box('Chair seat',(x,y,.56),(.68,.68,.09),color,bevel=.008)
    box('Chair back',(x,y+.31,1.03),(.68,.075,.89),color,bevel=.009)


def table(x=0,y=-.75,width=2.6,depth=1.1,height=1.25):
    box('Table top',(x,y,height),(width,depth,.12),'#bd8655',bevel=.016)
    for dx in [-width/2+.15,width/2-.15]:
        for dy in [-depth/2+.14,depth/2-.14]:
            box('Table leg',(x+dx,y+dy,height/2),(.12,.12,height),'#8d5735')


def window(x,y,z=2.2,width=1.5,height=1.4,night=False):
    box('Window glass',(x,y,z),(width,.07,height),'#27445f' if night else '#84c8e5',emission=.18 if night else .45)
    for dx in [-width/2,width/2]:
        box('Window jamb',(x+dx,y-.05,z),(.07,.12,height+.14),'#f9edd2')
    for dz in [-height/2,height/2]:
        box('Window sill',(x,y-.05,z+dz),(width+.12,.14,.08),'#f9edd2')
    box('Window vertical',(x,y-.10,z),(.045,.08,height),'#f9edd2')
    box('Window cross',(x,y-.10,z),(width,.08,.045),'#f9edd2')


def clock(x=0,y=2.86,z=2.7,radius=.46,hour=0):
    root=empty('Clock',(x,y,z))
    cylinder('Orange clock rim',(0,0,0),radius,.07,'#c77839',root,rotation=(math.pi/2,0,0))
    cylinder('Clock face',(0,-.044,0),radius*.90,.02,'#fff3cd',root,rotation=(math.pi/2,0,0),emission=.2)
    for i in range(12):
        a=i*math.tau/12
        ob=box('Clock tick',(.76*radius*math.sin(a),-.065,.76*radius*math.cos(a)),(.025,.015,.075),'#252b31',root)
        ob.rotation_euler[1]=a
    box('Hour hand',(0,-.077,radius*.21),(.035,.02,radius*.43),'#282d36',root)
    minute=box('Minute hand',(.02,-.09,radius*.32),(.018,.02,radius*.68),'#c4433e',root)
    minute.rotation_euler[1]=hour
    return root


def door(x=1.65,y=2.84,night=False,shadow=False):
    root=empty('Entrance door',(x,y,0))
    box('Door panel',(0,0,1.4),(1.45,.13,2.8),'#a6532e',root,bevel=.01)
    box('Frosted door glass',(0,-.082,1.89),(1.11,.035,1.38),'#b9cbd5',root)
    for dx in [-.78,.78]:
        box('Door frame',(dx,0,1.43),(.12,.22,2.99),'#f4e9d3',root)
    box('Door lintel',(0,0,2.92),(1.68,.22,.12),'#f4e9d3',root)
    box('Handle plate',(-.52,-.12,1.13),(.10,.035,.22),'#d9bb5c',root)
    box('Handle',(-.43,-.17,1.17),(.25,.10,.065),'#efcd64',root)
    box('Second lock',(-.53,-.12,.9),(.12,.04,.11),'#d9bb5c',root)
    box('Door mat',(x,y-.66,.015),(1.65,.85,.05),'#b74640')
    if shadow:
        silhouette(root,(0,-.107,1.9))
    return root


def silhouette(parent,pos=(0,0,0),hand=True):
    root=empty('Frosted silhouette',pos,parent)
    box('Shadow head',(.06,0,.14),(.34,.008,.42),'#8b98a6',root,bevel=.055)
    box('Shadow body',(.04,.003,-.35),(.58,.008,.63),'#94a0ae',root,bevel=.06)
    if hand:
        box('Hand shadow',(-.28,-.008,.12),(.20,.009,.29),'#647587',root,bevel=.035)
        for i in range(4):
            box('Shadow finger',(-.355+i*.052,-.008,.34+(i in [1,2])*.035),(.040,.009,.23),'#647587',root,bevel=.018)
        thumb=box('Shadow thumb',(-.14,-.008,.12),(.065,.009,.18),'#647587',root,bevel=.02)
        thumb.rotation_euler[1]=-.6
    return root


def room(color='#e4cda0',night=False,mirror=False):
    tile_floor()
    box('Ceiling',(0,0,4.05),(8.2,8.2,.10),'#e4dbc5')
    box('Left wall',(-4,0,2),(.16,8,4),color)
    box('Right wall',(4,0,2),(.16,8,4),color)
    if mirror:
        box('Back left',(-2.72,3,2),(2.55,.15,4),color)
        box('Back right',(2.72,3,2),(2.55,.15,4),color)
        box('Back upper',(0,3,3.7),(3,.15,.6),color)
        box('Back lower',(0,3,.30),(3,.15,.6),color)
        box('Reflection back',(0,6.6,2),(8,.15,4),'#c8d2cd')
        tile_floor(8,4,(0,4.5))
    else:
        box('Rear wall',(0,3.15,2),(8,.16,4),color)
    box('Baseboard',(0,3.04,.16),(8,.07,.17),'#a6764c')
    # A hanging fixture remains above the frame without sealing the set's lighting.
    box('Lamp stem',(0,1,3.65),(.04,.04,.55),'#403c35')
    box('Pendant',(0,1,3.36),(.74,.66,.22),'#fff2c5',emission=.8)


def house(x,y,color='#d7a7bf',roof='#a93b41',scale=1,night=False):
    r=empty('House',(x,y,0));r.scale=(scale,)*3
    box('House walls',(0,0,2.0),(3.2,2.5,4),color,r)
    box('House foundation',(0,0,.12),(3.35,2.62,.24),'#e7dcc5',r)
    for row in range(7):
        z=4.1+row*.19
        box('Stepped roof',(0,0,z),(3.55-row*.45,2.9,.22),roof,r)
    for wx in [-.92,.92]:
        for wz in [1.2,2.85]:
            box('Lit house window',(wx,-1.266,wz),(.64,.04,.85),'#ffdda0' if night else '#66b0d3',r,emission=.5)
            for dx in [-.36,.36]:box('House window frame',(wx+dx,-1.29,wz),(.07,.07,.97),'#f3e8d3',r)
            for dz in [-.46,.46]:box('House window frame',(wx,-1.29,wz+dz),(.78,.07,.07),'#f3e8d3',r)
    box('Front door',(0,-1.28,.95),(.75,.05,1.85),'#8f5032',r)
    box('Door knob',(.25,-1.33,.96),(.05,.05,.08),'#dab853',r)
    box('Front step',(0,-1.5,.10),(1.15,.52,.20),'#ddd7c9',r)
    return r


def tree(x,y,height=3):
    box('Tree trunk',(x,y,height*.43),(.26,.26,height*.86),'#8d6845')
    for dx,dy,dz,size in [(0,0,0,1.6),(.45,.2,.3,1),(-.45,-.15,.2,1.1),(0,0,.7,.85)]:
        box('Block leaves',(x+dx,y+dy,height+dz),(size,size,.85),'#55a657' if dx>=0 else '#3b9651')


def town(night=False,clock_tower=False):
    box('Grass',(0,3,-.12),(35,30,.2),'#4e9e63' if not night else '#304d43')
    tile_floor(8,13,(0,1),.9,('#d8ccb4','#e4d8bd'))
    colors=['#d99cb6','#b8a8d5','#95bcb6','#d9b784']
    roofs=['#c34f54','#7954ae','#37927a','#ba6849']
    for i,x in enumerate([-6,-2,2,6]):
        house(x,6.3,colors[i],roofs[i],.94,night)
    for x in [-5.3,5.3]:
        for y in [1,4]:tree(x,y,2.8)
    for x in [-3.7,3.7]:
        box('Flower bed',(x,2,.15),(.8,1.9,.28),'#816743')
        for j in range(7):
            box('Flower stem',(x,1.25+j*.24,.43),(.035,.035,.35),'#4e814a')
            box('Flower',(x,1.25+j*.24,.65),(.16,.16,.16),['#e7b946','#d76c8e','#8ba9e0'][j%3])
    box('Bench seat',(-1,2,.58),(2,.58,.14),'#ae7549')
    box('Bench back',(-1,2.26,.98),(2,.12,.74),'#bb8857')
    for x in [-1.7,-.3]:box('Bench support',(x,2,.29),(.13,.35,.58),'#665449')
    if clock_tower:
        box('Clock tower',(1.4,1.8,2.3),(1.15,1,4.6),'#dfd4a5')
        clock(1.4,1.22,3.77,.44)
        box('Tower roof',(1.4,1.8,4.7),(1.5,1.35,.2),'#9c6639')
    for i in range(5):
        box('Cloud',(-8+i*4,12,6+(i%2)*.8),(2.4,.7,.42),'#e9eff0',emission=.15)


def build_set(place,shot):
    night=shot.get('night',False)
    props={}
    if place in ['town','clocktown']:
        town(night,place=='clocktown')
        return props
    if place in ['exterior','yard']:
        box('Night lawn',(0,2,-.10),(25,20,.18),'#355b49')
        tile_floor(2.2,9,(0,0),.8,('#9eaaa8','#bac0b9'))
        house(0,3,'#7bafbc','#34596b',1.2,night=True)
        house(-5.2,5,'#b1a4bb','#785b94',1,night=True)
        house(5.5,5,'#a7bbaa','#546d63',1,night=True)
        for x in [-3.4,3.4]:tree(x,3,3)
        if place=='yard':
            box('Shed',(3.3,1.8,1.6),(2.2,2.4,3.2),'#9b694b')
            box('Shed door',(3.3,.56,1.2),(1.15,.08,2.35),'#71462f')
            box('Shed roof',(3.3,1.8,3.3),(2.7,2.8,.22),'#6a4936')
        for i in range(30):
            x=(i*1.73)%19-9;y=9+(i%3);z=5+(i*.67)%6
            box('Star',(x,y,z),(.045,.045,.045),'#f6e8b6',emission=2)
        light('Porch glow',(0,1.4,3.4),160,'#ffd4a0',1.4,target=(0,-1,1))
        return props
    if place=='shed':
        room('#b98a5c',night)
        for x in [-3.5,3.5]:
            for y in [1,2]:box('Crate',(x,y,.44),(.8,.8,.88),'#8e613b')
        for x in [-2,0,2]:box('Shed beam',(x,3.03,2),(.08,.08,4),'#89633e')
        light('Warm shed bulb',(0,1,3.2),200,'#ffc778',1.3)
        return props
    is_mirror=place in ['mirror','bathroom']
    room('#c4d8d8' if place=='bathroom' else '#e6cfa4',night,mirror=is_mirror)
    if place in ['kitchen','living','classroom','bedroom']:
        window(-2.3,3.03,2.3,1.45,1.45,night)
    if place=='kitchen':
        for x in [-2,-.7,.6]:
            box('Lower cabinet',(x,2.56,.57),(1.22,.78,1.14),'#72aab6')
            box('Counter',(x,2.53,1.18),(1.28,.88,.10),'#f4ebd8',bevel=.01)
            box('Cabinet handle',(x,2.14,.92),(.34,.05,.04),'#e7dec9')
            box('Wall cabinet',(x,2.85,2.7),(1.20,.44,.83),'#7daeb8')
        box('Fridge',(2.7,2.55,1.34),(1.1,.95,2.68),'#e1e3cf',bevel=.025)
        box('Fridge handle',(2.29,2.04,1.66),(.05,.05,.48),'#737f7c')
        box('Cooktop',(.6,2.52,1.25),(.7,.58,.025),'#41444b')
        cylinder('Pot',(.65,2.5,1.4),.22,.24,'#8b99a1')
        table(height=1.33 if shot.get('action')=='crawl' else 1.24)
        for x in [-.85,.85]:chair(x,.05)
        for x in [-.65,.65]:
            box('Plate',(x,-.78,1.32),( .65,.45,.035),'#f7f1df')
            box('Toast',(x,-.78,1.36),(.43,.29,.055),'#e6b553')
        box('Red cup',(.95,-.5,1.42),(.16,.16,.22),'#c94f47',bevel=.015)
        if shot.get('action')=='read':
            ob=box('Newspaper',(0,-.45,1.51),(.76,.025,.55),'#f3eedc')
            ob.rotation_euler[0]=-.35
            for i in range(6):box('Newspaper ink',(0,-.48,1.34+i*.07),(.65,.018,.012),'#92998f')
    elif place=='living':
        box('Sofa plinth',(0,.45,.25),(2.9,1.1,.4),'#a63d69',bevel=.02)
        box('Sofa seat',(0,.23,.55),(2.65,1.05,.25),'#d85991',bevel=.03)
        box('Sofa back',(0,.86,1.03),(2.9,.3,1.2),'#cc4f85',bevel=.02)
        for x in [-1.5,1.5]:box('Sofa arm',(x,.38,.76),(.29,1.23,.81),'#dc6596',bevel=.02)
        for x in [-.95,.95]:box('Cushion',(x,.42,.83),(.49,.26,.48),'#edc351',bevel=.025)
        table(0,-1.3,2.2,.8,.60)
        box('Coffee tray',(.2,-1.3,.69),(.78,.46,.08),'#e7d5b3')
        box('TV stand',(-2.6,2.35,.47),(1.8,.7,.95),'#75513b')
        box('Television',(-2.6,2.28,1.65),(1.65,.20,1.35),'#25292c',bevel=.02)
        box('TV screen',(-2.6,2.16,1.65),(1.44,.035,1.14),'#4c8eaf',emission=.6)
        box('TV presenter',(-2.6,2.11,1.44),(.60,.04,.57),'#d5e8e7')
        box('TV presenter head',(-2.6,2.08,1.88),(.45,.08,.49),'#deb78b')
        text('TV banner','HABER',(-2.6,2.06,1.18),.12,'#ffffff')
        if shot.get('tv_mute'):text('TV mute','×',(-2.6,2.02,1.86),.42,'#e9494b')
    elif place=='classroom':
        box('Board frame',(0,3.01,2.4),(4.5,.12,1.8),'#9c6b42')
        box('Green board',(0,2.93,2.4),(4.3,.04,1.62),'#2e6a4c')
        text('Lesson','2 + 3 = 5\nA  B  C',(-.4,2.89,2.5),.32,'#e7e9d8')
        table(0,-.8,2.25,1.05,1.20)
        chair(0,.05,'#4b99b2')
        for x in [-2.8,2.8]:
            table(x,1,.95,.65,.95);chair(x,1.5,'#4b99b2')
        for x in [-.55,.55]:box('Exercise book',(x,-.83,1.29),(.50,.37,.06),'#c76b57')
    elif place in ['hall','stairs']:
        door(1.45,2.95,night,shot.get('shadow',False))
        clock(-.3,2.97,2.9,.44,.10 if shot.get('start',0)>49 else 0)
        table(-1.15,1.65,1.8,.55,1.03)
        if place=='stairs':
            for i in range(7):
                x=.45-i*.43;h=(i+1)*.20
                box('Stair tread',(x,0,h/2),(.44,1.25,h),'#ab7048')
                box('Tread nosing',(x+.02,-.02,h),(.48,1.3,.06),'#deb57b')
                box('Rail spindle',(x,.63,h+.6),(.035,.035,1.2),'#e6d9bb')
            rail=box('Stair handrail',(-.84,.63,1.75),(3.18,.09,.10),'#6e4733')
            rail.rotation_euler[1]=.44
    elif is_mirror:
        for x in [-1.42,1.42]:box('Mirror vertical frame',(x,2.94,2.10),(.12,.18,2.95),'#79533c')
        for z in [.62,3.58]:box('Mirror horizontal frame',(0,2.94,z),(2.95,.18,.12),'#79533c')
        if shot.get('camera')=='mirror_detail' or shot.get('covered'):
            box('Mirror silver',(0,3.02,2.10),(2.75,.015,2.82),'#a9c3c8',emission=.15)
        if place=='bathroom':
            box('Vanity',(0,2.5,.48),(2.5,.92,.95),'#c2cdc5')
            box('Basin top',(0,2.43,1.02),(2.65,1.06,.16),'#eeeede',bevel=.025)
            box('Basin recess',(0,2.25,1.11),(1.35,.58,.028),'#96b3ba')
            box('Tap',(0,2.65,1.25),(.06,.07,.30),'#9caeaf')
            box('Tap spout',(0,2.52,1.39),(.06,.30,.06),'#9caeaf')
        if shot.get('covered'):
            box('Towel',(0,2.77,2.1),(2.3,.08,2.35),'#df9c9c')
            for z in [1.25,2.45]:box('Towel stripe',(0,2.715,z),(2.3,.018,.08),'#e8ccba')
        if shot.get('towel_floor'):
            box('Fallen towel',(.9,.1,.04),(1.6,.9,.06),'#df9c9c')
        light('Mirror room fill',(0,4.6,3.6),650,'#fff1cf',3,target=(0,4.3,1.8))
    elif place=='bedroom':
        box('Bed frame',(0,.40,.42),(2.0,3.65,.30),'#a46842',bevel=.015)
        box('Mattress',(0,.40,.67),(1.88,3.54,.25),'#e9e5d7',bevel=.04)
        box('Headboard',(0,2.2,1.12),(2.06,.14,1.75),'#a56942')
        box('Pillow',(0,1.70,.87),(1.5,.66,.19),'#f5eddb',bevel=.04)
        box('Folded duvet',(0,-.6,.85),(1.85,1.40,.16),'#687bc3',bevel=.03)
        box('Nightstand',(-1.4,1.5,.55),(.65,.7,1.1),'#bf8c5c')
        box('Lamp shade',(-1.4,1.5,1.4),(.40,.40,.52),'#fff0b9',emission=.8)
        clock(-2.6,2.94,2.83,.4)
        window(1.7,3.02,2.2,1.70,1.65,night)
        if shot.get('shadow'):
            silhouette(None,(1.7,2.94,2.2))
        for x in [.72,2.68]:box('Curtain',(x,2.85,2.2),(.22,.14,2.0),'#e5bc58')
    if shot.get('note'):
        root=empty('Note card',(0,-.65,1.9))
        box('Paper',(0,0,0),(1.25,.025,.77),'#fff4d7',root)
        for z in [-.25,0,.25]:box('Paper ruling',(0,-.016,z),(1.2,.006,.008),'#b5c4c8',root)
        text('Written warning',shot['note'],(0,-.026,0),.18,'#294f77',root)
    return props
