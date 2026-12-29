import bpy, math, os
from mathutils import Vector

MODEL = os.environ.get("CHARACTER_GLB", "test_3d/man.glb")
OUT = os.environ.get("VIDEO_SILENT", "test_3d/scene_silent.mp4")
DURATION = float(os.environ.get("VIDEO_DURATION", "35"))
FPS = 15
FRAMES = int(DURATION * FPS)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.armatures):
    pass

def mat(name, color, rough=0.55, metallic=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic
    return m

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Soft edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()

floor=mat("Dark polished concrete",(0.045,0.055,0.075),0.28)
wall=mat("Midnight blue plaster",(0.035,0.055,0.09),0.82)
wood=mat("Aged walnut door",(0.19,0.075,0.035),0.38)
metal=mat("Brushed brass",(0.55,0.34,0.11),0.22,0.75)
screen=mat("Phone glass",(0.008,0.015,0.025),0.12,0.2)
cube("Floor",(0,0,-0.12),(8,9,0.2),floor)
cube("Back wall",(0,3.8,2.1),(8,0.2,4.4),wall)
cube("Left wall",(-4,0,2.1),(0.2,8,4.4),wall)
door=cube("Old wooden door",(0,3.62,1.2),(1.25,0.12,2.4),wood,0.035)
for z in (0.55,1.15,1.75):
    cube("Door inset",(0,3.54,z),(0.92,0.025,0.42),wood,0.025)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.055, location=(0.47,3.48,1.05))
knob=bpy.context.object; knob.name="Brass door handle"; knob.data.materials.append(metal)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.75,0.3,0.035))
phone=bpy.context.object; phone.name="Phone"; phone.dimensions=(0.19,0.34,0.035)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); phone.data.materials.append(screen)
phone.rotation_euler[2]=0.2

# Import the CC0 realistic adult male model with its embedded PBR textures and rig.
if not os.path.exists(MODEL):
    raise RuntimeError("Missing character model: "+MODEL)
bpy.ops.import_scene.gltf(filepath=MODEL)
imported=list(bpy.context.selected_objects)
armatures=[o for o in imported if o.type=="ARMATURE"]
meshes=[o for o in imported if o.type=="MESH"]
if not meshes:
    raise RuntimeError("The downloaded GLB did not contain a character mesh.")
for o in imported:
    o.location.x += 0.0
# Keep imported model close to the doorway, facing toward camera.
root=armatures[0] if armatures else meshes[0]
root.location=(0.0,0.75,0.0)
root.rotation_euler[2]=math.pi
# Use the included walk/run action if present.
actions=list(bpy.data.actions)
if armatures and actions:
    arm=armatures[0]
    if not arm.animation_data: arm.animation_data_create()
    walk=next((a for a in actions if "walk" in a.name.lower()), None)
    run=next((a for a in actions if "run" in a.name.lower()), None)
    chosen=walk or run or actions[0]
    arm.animation_data.action=chosen
    # Repeat the clip across the shot.
    try:
        track=arm.animation_data.nla_tracks.new(); track.name="Character motion"
        strip=track.strips.new(chosen.name,1,chosen)
        strip.repeat=max(1.0,FRAMES/max(1,chosen.frame_range[1]-chosen.frame_range[0]))
        arm.animation_data.action=None
    except Exception:
        pass
# Subtle cinematic movement even if the imported rig has no usable action.
root.keyframe_insert(data_path="location",frame=1)
root.location.x=-0.22; root.keyframe_insert(data_path="location",frame=FRAMES//2)
root.location.x=0.05; root.keyframe_insert(data_path="location",frame=FRAMES)

# Cinematic camera and warm practical lighting.
bpy.ops.object.camera_add(location=(3.7,-6.6,2.35))
cam=bpy.context.object; cam.name="Cinematic camera"; bpy.context.scene.camera=cam
aim(cam,(0,1.7,1.0)); cam.data.lens=42
cam.keyframe_insert(data_path="location",frame=1)
cam.location=(2.4,-5.3,2.0); aim(cam,(0,2.0,1.05)); cam.keyframe_insert(data_path="location",frame=FRAMES//2)
cam.location=(0.8,-4.8,1.75); aim(cam,(0.1,2.0,1.1)); cam.keyframe_insert(data_path="location",frame=FRAMES)

def area(name, loc, power, color, size, target):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size; aim(l,target)
area("Warm doorway key",(1.2,2.4,3.4),850,(1.0,0.57,0.31),3.0,(0,0.6,1.0))
area("Cool cinematic fill",(-3,-2,2.5),1100,(0.22,0.42,1.0),4.0,(0,0.8,1.0))
area("Rim light",(0,4,3.1),900,(1.0,0.78,0.48),2.0,(0,0.8,1.0))

scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples=24
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.fps=FPS; scene.frame_start=1; scene.frame_end=FRAMES
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"
scene.render.filepath=os.path.splitext(OUT)[0] + "_frames/frame_"
os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)
scene.world.color=(0.025,0.025,0.04)
scene.view_settings.view_transform="AgX" if hasattr(scene.view_settings,"view_transform") else "Standard"
scene.camera.data.dof.use_dof=True
scene.camera.data.dof.focus_distance=7.0; scene.camera.data.dof.aperture_fstop=4.0
scene.frame_set(1)
bpy.ops.render.render(animation=True)
print("BLENDER_RENDER_OK",OUT,FRAMES)
