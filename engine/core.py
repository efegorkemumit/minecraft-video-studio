"""Small deterministic Blender geometry toolkit for editable block animation."""
import math
import bpy
from mathutils import Vector

MATS = {}
MESHES = {}
FONT = None


def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for collection in [bpy.data.meshes,bpy.data.curves,bpy.data.actions,bpy.data.materials,bpy.data.cameras,bpy.data.lights,bpy.data.worlds]:
        for data in list(collection):
            if not data.users:
                collection.remove(data)
    MATS.clear()
    MESHES.clear()


def linear(x):
    return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4


def material(color, emission=0, roughness=.78, metallic=0):
    key = (color, emission, roughness, metallic)
    if key in MATS:
        return MATS[key]
    rgb = tuple(linear(int(color[i:i+2],16)/255) for i in (1,3,5))
    m = bpy.data.materials.new(color)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*rgb,1)
    bs.inputs['Roughness'].default_value = roughness
    bs.inputs['Metallic'].default_value = metallic
    if emission:
        bs.inputs['Emission Color'].default_value = (*rgb,1)
        bs.inputs['Emission Strength'].default_value = emission
    MATS[key] = m
    return m


def empty(name, pos=(0,0,0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    return obj


def box(name, pos, size, color, parent=None, bevel=0, emission=0):
    mat = material(color, emission)
    key = tuple(size)+(color,emission)
    mesh = MESHES.get(key)
    if mesh is None:
        x,y,z = (a/2 for a in size)
        vertices = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        mesh = bpy.data.meshes.new(name+'Mesh')
        mesh.from_pydata(vertices,[],faces)
        mesh.materials.append(mat)
        mesh.update()
        MESHES[key] = mesh
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    if bevel:
        mod = obj.modifiers.new('Tiny edge highlights','BEVEL')
        mod.width = bevel
        mod.segments = 1
    return obj


def cylinder(name,pos,radius,depth,color,parent=None,rotation=(0,0,0),vertices=32,emission=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth)
    obj=bpy.context.object
    obj.name=name
    obj.parent=parent
    obj.location=pos
    obj.rotation_euler=rotation
    obj.data.materials.append(material(color,emission))
    return obj


def text(name, body, pos, size=.2, color='#22252a', parent=None, align='CENTER', rotation=(math.pi/2,0,0)):
    global FONT
    if FONT is None:
        try:
            FONT=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
        except RuntimeError:
            FONT=False
    curve=bpy.data.curves.new(name,'FONT')
    curve.body=body
    curve.size=size
    curve.align_x=align
    curve.align_y='CENTER'
    curve.space_line=1.05
    curve.extrude=.0005
    if FONT:
        curve.font=FONT
    curve.materials.append(material(color,.15))
    obj=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    obj.location=pos
    obj.rotation_euler=rotation
    return obj


def aim(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def light(name,pos,power,color='#ffffff',size=5,target=(0,0,1)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.color=tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
    data.shape='DISK'
    data.size=size
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=pos
    aim(obj,target)
    return obj


def setup_scene(width,height,fps,night=False,samples=24,indoor=False):
    scene=bpy.context.scene
    scene.render.engine='BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples=samples
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.fps=fps
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.image_settings.compression=15
    scene.render.film_transparent=False
    scene.render.use_file_extension=True
    scene.world=bpy.data.worlds.new('Night world' if night else 'Day world')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.01,.016,.06,1) if night else (.18,.48,.90,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=1
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=-.25 if night else -.65
    scene.render.dither_intensity=.25
    light('Key softbox',(-2.7,-3.2,3.6 if indoor else 6),260 if night else 420,'#ffdab0' if night else '#fff1df',3.5)
    light('Cool fill',(3,-1.5,3.4 if indoor else 4),120 if night else 210,'#c1dcff',3.2)
    light('Edge light',(1,2.5,3.6 if indoor else 5),180,'#ffe5bf',2.5)
    return scene


def key(obj,frame,fields=('location','rotation_euler','scale')):
    for field in fields:
        obj.keyframe_insert(data_path=field,frame=frame)


def linear_keys():
    for action in bpy.data.actions:
        # Blender 4.5 retains this compatibility interface for these inserted curves.
        try:
            curves=action.fcurves
        except AttributeError:
            curves=[]
        for curve in curves:
            for point in curve.keyframe_points:
                point.interpolation='LINEAR'
