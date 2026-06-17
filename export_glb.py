import bpy, os
BASE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,'kinetic_forge.blend'))
# Export an animated GLB so GitHub has the actual 3D model, not only the video.
bpy.ops.export_scene.gltf(
    filepath=os.path.join(BASE,'site','kinetic_forge.glb'),
    export_format='GLB',
    export_animations=True,
    export_lights=True,
    export_cameras=True,
    export_yup=True,
    export_apply=False,
)
print('exported animated GLB')
