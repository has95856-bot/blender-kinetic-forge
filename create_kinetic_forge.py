import bpy, math, os, random
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'renders')
os.makedirs(OUT, exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 144
scene.frame_set(1)
scene.render.fps = 24
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100

# Render engine setup
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples = 64
except Exception:
    pass
try:
    scene.eevee.use_bloom = True
    scene.eevee.bloom_intensity = 0.12
    scene.eevee.bloom_radius = 6
except Exception:
    pass
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look = 'High Contrast'
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

# Helpers
random.seed(7)

def mat(name, color, metallic=0, roughness=0.35, emission=None, strength=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        try: bsdf.inputs['Base Color'].default_value = color
        except Exception: pass
        if 'Metallic' in bsdf.inputs: bsdf.inputs['Metallic'].default_value = metallic
        if 'Roughness' in bsdf.inputs: bsdf.inputs['Roughness'].default_value = roughness
        if emission:
            if 'Emission Color' in bsdf.inputs:
                bsdf.inputs['Emission Color'].default_value = emission
            if 'Emission Strength' in bsdf.inputs:
                bsdf.inputs['Emission Strength'].default_value = strength
    return m

obsidian = mat('obsidian black anodized metal', (0.012,0.014,0.025,1), 0.75, 0.22)
gunmetal = mat('brushed gunmetal bevels', (0.22,0.25,0.30,1), 0.9, 0.18)
chrome = mat('liquid chrome edges', (0.75,0.82,0.9,1), 1, 0.1)
cyan = mat('cyan plasma emission', (0.0,0.75,1.0,1), 0, 0.05, (0.0,0.85,1,1), 4.5)
magenta = mat('magenta ion emission', (1.0,0.05,0.65,1), 0, 0.08, (1,0.04,0.55,1), 3.2)
gold = mat('warm gold circuitry', (1.0,0.62,0.20,1), 1, 0.18, (1,0.45,0.08,1), 0.4)

# World background
bpy.context.scene.world = bpy.data.worlds.new('deep space gradient') if not bpy.context.scene.world else bpy.context.scene.world
bpy.context.scene.world.color = (0.005, 0.007, 0.014)

# Ground/reflection plane
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=4.2, depth=0.08, location=(0,0,-1.35))
base = bpy.context.object
base.name = 'floating obsidian display plinth'
base.data.materials.append(obsidian)
bpy.ops.object.shade_smooth()

# Core orb
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.92, location=(0,0,0))
core = bpy.context.object
core.name = 'animated cyan plasma core'
core.data.materials.append(cyan)
bpy.ops.object.shade_smooth()
core.keyframe_insert('scale', frame=1)
for f, s in [(36,1.15),(72,0.95),(108,1.18),(144,1.0)]:
    scene.frame_set(f); core.scale=(s,s,s); core.keyframe_insert('scale', frame=f)

# Inner black faceted shell
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.12, location=(0,0,0))
shell=bpy.context.object
shell.name='cracked obsidian containment shell'
shell.data.materials.append(obsidian)
bpy.ops.object.shade_smooth()
shell.rotation_euler=(0.3,0.4,0.1)
shell.keyframe_insert('rotation_euler', frame=1)
scene.frame_set(144); shell.rotation_euler=(0.3,0.4,math.radians(360)); shell.keyframe_insert('rotation_euler', frame=144)

# Orbit rings as torus objects with cuts/tilts
rings=[]
for i,(major,minor,tilt,material,name) in enumerate([
    (1.65,0.035,0,chrome,'equatorial chrome gyro ring'),
    (2.05,0.028,62,gunmetal,'tilted dark matter ring A'),
    (2.45,0.022,-58,gold,'tilted golden data ring B'),
    (2.85,0.018,90,cyan,'outer cyan halo ring'),
]):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=160, minor_segments=12, location=(0,0,0))
    r=bpy.context.object; r.name=name; r.data.materials.append(material); bpy.ops.object.shade_smooth()
    r.rotation_euler=(math.radians(tilt), math.radians(tilt/3), math.radians(i*20))
    r.keyframe_insert('rotation_euler', frame=1)
    scene.frame_set(144)
    speed = 360*(1+i*0.55)
    r.rotation_euler=(math.radians(tilt+speed), math.radians(tilt/3+speed*0.25), math.radians(i*20+speed))
    r.keyframe_insert('rotation_euler', frame=144)
    rings.append(r)

# Mechanical fins / petals
for i in range(16):
    ang = i*math.tau/16
    x,y = math.cos(ang)*1.55, math.sin(ang)*1.55
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,y,0))
    fin=bpy.context.object
    fin.name=f'articulated armor fin {i:02d}'
    fin.dimensions=(0.08,0.32,0.95)
    fin.rotation_euler=(math.radians(8),0,ang+math.pi/2)
    fin.data.materials.append(gunmetal if i%2 else chrome)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fin.keyframe_insert('rotation_euler', frame=1)
    scene.frame_set(72)
    fin.rotation_euler=(math.radians(35+8*math.sin(i)),0,ang+math.pi/2+math.radians(8))
    fin.keyframe_insert('rotation_euler', frame=72)
    scene.frame_set(144)
    fin.rotation_euler=(math.radians(8),0,ang+math.pi/2+math.radians(16))
    fin.keyframe_insert('rotation_euler', frame=144)

# Floating energy shards
for i in range(52):
    radius=random.uniform(2.4,4.0); ang=random.uniform(0,math.tau); z=random.uniform(-1.0,1.7)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.025,0.08), location=(math.cos(ang)*radius, math.sin(ang)*radius, z))
    sh=bpy.context.object; sh.name='orbiting glowing shard'
    sh.scale=(1, random.uniform(0.35,1.9), random.uniform(0.25,1.2))
    sh.data.materials.append(cyan if i%3 else magenta)
    sh.rotation_euler=(random.random()*3, random.random()*3, random.random()*3)
    sh.keyframe_insert('location', frame=1); sh.keyframe_insert('rotation_euler', frame=1)
    scene.frame_set(144)
    ang2=ang+random.choice([-1,1])*random.uniform(0.6,1.8)
    sh.location=(math.cos(ang2)*radius, math.sin(ang2)*radius, z+random.uniform(-0.25,0.25))
    sh.rotation_euler=(sh.rotation_euler.x+2, sh.rotation_euler.y+1.2, sh.rotation_euler.z+3.1)
    sh.keyframe_insert('location', frame=144); sh.keyframe_insert('rotation_euler', frame=144)

# Energy arcs: bezier circles as glowing curves
for i in range(9):
    curve=bpy.data.curves.new(f'plasma lightning arc {i}', 'CURVE')
    curve.dimensions='3D'; curve.resolution_u=18; curve.bevel_depth=0.008+0.003*(i%3); curve.bevel_resolution=3
    spl=curve.splines.new('POLY'); spl.points.add(5)
    for j,p in enumerate(spl.points):
        a=(j/5)*math.tau + i*.32
        rad=1.35+0.45*math.sin(j+i)
        p.co=(math.cos(a)*rad, math.sin(a)*rad, -0.7+j*0.28, 1)
    obj=bpy.data.objects.new(curve.name, curve); bpy.context.collection.objects.link(obj)
    obj.data.materials.append(cyan if i%2 else magenta)
    obj.rotation_euler=(math.radians(i*17), math.radians(i*9), math.radians(i*21))
    obj.keyframe_insert('rotation_euler', frame=1)
    scene.frame_set(144); obj.rotation_euler=(obj.rotation_euler.x+1.5, obj.rotation_euler.y+2.7, obj.rotation_euler.z+3.4); obj.keyframe_insert('rotation_euler', frame=144)

# Starfield backdrop
for i in range(180):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=random.uniform(0.006,0.025), location=(random.uniform(-8,8), random.uniform(4,10), random.uniform(-3,4)))
    st=bpy.context.object; st.name='distant star'; st.data.materials.append(cyan if random.random()<.2 else chrome)

# Lights
bpy.ops.object.light_add(type='AREA', location=(-3.8,-3,4.8)); l=bpy.context.object; l.name='large softbox key'; l.data.energy=420; l.data.size=5
bpy.ops.object.light_add(type='POINT', location=(0,0,1.2)); p=bpy.context.object; p.name='core glow point light'; p.data.color=(0.0,0.75,1.0); p.data.energy=650; p.data.shadow_soft_size=5
bpy.ops.object.light_add(type='POINT', location=(2.7,-2.8,1.4)); q=bpy.context.object; q.name='magenta rim light'; q.data.color=(1.0,0.05,0.65); q.data.energy=180; q.data.shadow_soft_size=3

# Camera cinematic orbit
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,0.15)); target=bpy.context.object; target.name='camera target'
bpy.ops.object.camera_add(location=(4.7,-6.0,2.6), rotation=(math.radians(67),0,math.radians(39)))
cam=bpy.context.object; scene.camera=cam
track=cam.constraints.new(type='TRACK_TO'); track.track_axis='TRACK_NEGATIVE_Z'; track.up_axis='UP_Y'; track.target=target
cam.keyframe_insert('location', frame=1)
scene.frame_set(72); cam.location=(3.2,-5.1,2.0); cam.keyframe_insert('location', frame=72)
scene.frame_set(144); cam.location=(-4.2,-5.4,2.7); cam.keyframe_insert('location', frame=144)

# Blender 5 action internals changed; default Bezier interpolation is enough for this cinematic pass.

# Add title text as 3D object (English only to avoid Arabic glyph issues in Blender render)
font_curve=bpy.data.curves.new('title curve','FONT')
font_curve.body='KINETIC FORGE'
font_curve.align_x='CENTER'; font_curve.align_y='CENTER'; font_curve.size=.22; font_curve.extrude=.012
font_obj=bpy.data.objects.new('floating title KINETIC FORGE', font_curve); bpy.context.collection.objects.link(font_obj)
font_obj.location=(0,-2.85,-1.05); font_obj.rotation_euler=(math.radians(78),0,0); font_obj.data.materials.append(gold)
font_obj.keyframe_insert('scale', frame=1); scene.frame_set(60); font_obj.scale=(1.08,1.08,1.08); font_obj.keyframe_insert('scale', frame=60); scene.frame_set(144); font_obj.scale=(1,1,1); font_obj.keyframe_insert('scale', frame=144)

# Output settings: Blender 5 on this machine exposes image formats only, so render PNG frames
# and combine with FFmpeg in the next step.
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'

# Save .blend for GitHub
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,'kinetic_forge.blend'))

# Render still poster and animation frames
scene.frame_set(72)
scene.render.filepath=os.path.join(OUT, 'poster.png')
bpy.ops.render.render(write_still=True)
frames_dir=os.path.join(OUT, 'frames')
os.makedirs(frames_dir, exist_ok=True)
scene.render.filepath=os.path.join(frames_dir, 'frame_')
bpy.ops.render.render(animation=True)
print('DONE kinetic forge frames')
