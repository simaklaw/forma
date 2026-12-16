# FitPulse original Blender rig foundation
# Blender 4.x: blender --background --python tools/blender/build_fitpulse_rig.py
# Generates an editable .blend scene and a review PNG. Blockout only; not app-approved.
import bpy
from mathutils import Vector

def mat(name, color, rough=.55):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=rough
    return m
SKIN=mat("FP | skin",(.58,.31,.22)); TOP=mat("FP | forest fabric",(.025,.16,.12),.8)
SHORTS=mat("FP | graphite fabric",(.045,.055,.06),.85); ACCENT=mat("FP | sage",(.28,.5,.36))
SHOE=mat("FP | shoe",(.018,.022,.025),.9)

def bind(o, arm, bone):
    g=o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))),1,"REPLACE")
    mod=o.modifiers.new("FitPulse armature","ARMATURE"); mod.object=arm
    world=o.matrix_world.copy()
    o.parent=arm
    o.matrix_parent_inverse=arm.matrix_world.inverted()
    o.matrix_world=world

def ball(name, xyz, sca, material, arm, bone):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=xyz)
    o=bpy.context.object; o.name=name; o.scale=sca
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    for f in o.data.polygons:f.use_smooth=True
    bind(o,arm,bone); return o

def rod(name,a,b,r1,r2,material,arm,bone):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r1,radius2=r2,depth=d.length,location=(a+b)/2)
    o=bpy.context.object; o.name=name; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y")
    o.data.materials.append(material)
    bevel=o.modifiers.new("Soft edges","BEVEL"); bevel.width=min(r1,r2)*.22; bevel.segments=3
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    for f in o.data.polygons:f.use_smooth=True
    bind(o,arm,bone); return o

def rig(label, ox):
    ad=bpy.data.armatures.new(label+" skeleton"); arm=bpy.data.objects.new(label+" rig",ad); bpy.context.collection.objects.link(arm); arm.location.x=ox
    bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    bones={"root":((0,0,.06),(0,0,.95),None),"pelvis":((0,0,.92),(0,0,1.12),"root"),
    "spine":((0,0,1.08),(0,0,1.43),"pelvis"),"chest":((0,0,1.38),(0,0,1.63),"spine"),
    "neck":((0,0,1.60),(0,0,1.78),"chest"),"head":((0,0,1.76),(0,0,2.02),"neck")}
    for side,s in (("L",1),("R",-1)):
        bones.update({"upper_arm."+side:((s*.19,0,1.59),(s*.43,0,1.43),"chest"),
        "forearm."+side:((s*.43,0,1.43),(s*.66,0,1.28),"upper_arm."+side),
        "hand."+side:((s*.66,0,1.28),(s*.77,0,1.24),"forearm."+side),
        "thigh."+side:((s*.105,0,1.00),(s*.12,0,.55),"pelvis"),
        "shin."+side:((s*.12,0,.55),(s*.12,0,.13),"thigh."+side),
        "foot."+side:((s*.12,0,.13),(s*.12,-.17,.09),"shin."+side)})
    for n,(h,t,par) in bones.items():
        b=ad.edit_bones.new(n); b.head=h; b.tail=t
        if par:b.parent=ad.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT"); arm.select_set(False); arm.show_in_front=True
    arm["status"]="blockout_not_approved"; return arm

def character(label,ox,female=False):
    arm=rig(label,ox)
    def p(x,y,z):return (ox+x,y,z)
    tw=.222 if female else .235; hw=.198 if female else .185
    ball(label+" pelvis",p(0,0,1.0),(hw,.115,.145),SHORTS,arm,"pelvis")
    ball(label+" abdomen",p(0,0,1.31),(tw*.78,.105,.205),TOP,arm,"spine")
    ball(label+" chest",p(0,0,1.53),(tw,.125,.19),TOP,arm,"chest")
    ball(label+" neck",p(0,0,1.72),(.067,.067,.095),SKIN,arm,"neck")
    ball(label+" head",p(0,-.005,1.89),(.112,.105,.145),SKIN,arm,"head")
    for s,side in ((1,"L"),(-1,"R")):
        ball(label+" shoulder "+side,p(s*.205,0,1.57),(.105,.105,.105),TOP,arm,"chest")
        rod(label+" upper arm "+side,p(s*.22,0,1.55),p(s*.43,0,1.40),.073,.057,SKIN,arm,"upper_arm."+side)
        ball(label+" elbow "+side,p(s*.43,0,1.40),(.057,.058,.06),SKIN,arm,"upper_arm."+side)
        rod(label+" forearm "+side,p(s*.43,0,1.40),p(s*.66,0,1.25),.055,.038,SKIN,arm,"forearm."+side)
        ball(label+" palm "+side,p(s*.70,-.005,1.235),(.052,.035,.073),SKIN,arm,"hand."+side)
        for i in range(4):
            x=s*(.674+i*.018); z=1.205-abs(1.5-i)*.006
            rod(label+" finger "+side+str(i),p(x,-.008,z),p(x+s*.008,-.012,z-.055),.012,.009,SKIN,arm,"hand."+side)
        rod(label+" thumb "+side,p(s*.675,-.005,1.255),p(s*.635,-.012,1.205),.018,.012,SKIN,arm,"hand."+side)
        ball(label+" hip "+side,p(s*.105,0,.99),(.105,.115,.13),SHORTS,arm,"pelvis")
        rod(label+" thigh "+side,p(s*.105,0,.94),p(s*.12,0,.55),.095,.068,SKIN,arm,"thigh."+side)
        ball(label+" knee "+side,p(s*.12,0,.54),(.069,.072,.07),SKIN,arm,"thigh."+side)
        rod(label+" shin "+side,p(s*.12,0,.53),p(s*.12,0,.13),.064,.038,SKIN,arm,"shin."+side)
        ball(label+" ankle "+side,p(s*.12,0,.13),(.04,.045,.045),SKIN,arm,"shin."+side)
        ball(label+" shoe "+side,p(s*.12,-.085,.075),(.075,.145,.055),SHOE,arm,"foot."+side)
        rod(label+" shorts seam "+side,p(s*.19,-.105,1.0),p(s*.19,-.105,.88),.008,.008,ACCENT,arm,"pelvis")
    arm["variant"]="female" if female else "male"

def main():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    character("MALE",-1.05,False); character("FEMALE",1.05,True)
    floor=mat("FP | stage",(.022,.03,.032),.95)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005)); bpy.context.object.name="Stage"; bpy.context.object.data.materials.append(floor)
    bpy.ops.object.camera_add(location=(0,-6.8,2.25)); cam=bpy.context.object
    target=Vector((0,0,1.02)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO"; cam.data.ortho_scale=4.65; bpy.context.scene.camera=cam
    for name,loc,power,size in [("Key",(-3,-4,5),850,4),("Fill",(3,-2,3),500,3),("Rim",(0,2,4),900,2.5)]:
        bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size
        l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat("-Z","Y").to_euler()
    sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE_NEXT"; sc.render.resolution_x=1200; sc.render.resolution_y=900
    sc.render.image_settings.file_format="PNG"; sc.view_settings.view_transform="AgX"; sc.render.filepath="//fitpulse_rig_foundation.png"
    bpy.ops.wm.save_as_mainfile(filepath="//fitpulse_rig_foundation.blend"); bpy.ops.render.render(write_still=True)
if __name__=="__main__":main()
