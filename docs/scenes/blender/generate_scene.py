
import bpy
import json
from pathlib import Path
from mathutils import Vector

# --------------------------------
# GOTHIC SCENE GENERATOR v0.1
# --------------------------------

SCENE_FILE = Path(
    bpy.path.abspath("//docs/scenes/scene_001.json")
)

# Read scene specification
if not SCENE_FILE.exists():
    raise FileNotFoundError(
        f"Scene specification not found: {SCENE_FILE}"
    )

with open(SCENE_FILE, "r", encoding="utf-8") as file:
    config = json.load(file)

# Clear existing scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Scene dimensions
width, depth, height = config["environment"]["dimensions"]

# Material helper
def make_material(name, color, roughness=0.8):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.roughness = roughness
    return material

dark_wood = make_material(
    "Dark Victorian Wood", (0.12, 0.045, 0.025)
)

stone = make_material(
    "Old Stone", (0.16, 0.14, 0.13)
)

floor_mat = make_material(
    "Dark Floor", (0.055, 0.045, 0.04)
)

gold = make_material(
    "Aged Gold", (0.45, 0.25, 0.07)
)

# Basic cube generator
def create_cube(name, location, scale, material):
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=location
    )

    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    obj.data.materials.append(material)

    bevel = obj.modifiers.new("Soft Edges", "BEVEL")
    bevel.width = 0.04
    bevel.segments = 2

    return obj

# --------------------------------
# ROOM
# --------------------------------

create_cube(
    "Room Floor",
    (0, 0, 0),
    (width, depth, 0.2),
    floor_mat
)

create_cube(
    "Back Wall",
    (0, depth / 2, height / 2),
    (width, 0.2, height),
    stone
)

create_cube(
    "Left Wall",
    (-width / 2, 0, height / 2),
    (0.2, depth, height),
    stone
)

create_cube(
    "Right Wall",
    (width / 2, 0, height / 2),
    (0.2, depth, height),
    stone
)

# --------------------------------
# FIREPLACE
# --------------------------------

create_cube(
    "Fireplace Base",
    (0, depth / 2 - 0.25, 0.65),
    (2, 0.5, 1.3),
    stone
)

create_cube(
    "Fireplace Mantel",
    (0, depth / 2 - 0.25, 1.45),
    (2.3, 0.7, 0.18),
    gold
)

# --------------------------------
# WRITING DESK
# --------------------------------

create_cube(
    "Writing Desk Top",
    (0, 0.3, 1),
    (2, 0.9, 0.15),
    dark_wood
)

for x in [-0.85, 0.85]:
    for y in [0, 0.6]:
        create_cube(
            "Desk Leg",
            (x, y, 0.5),
            (0.12, 0.12, 1),
            dark_wood
        )

# --------------------------------
# CHAIR
# --------------------------------

create_cube(
    "Chair Seat",
    (0, -1.2, 0.65),
    (0.65, 0.65, 0.15),
    dark_wood
)

create_cube(
    "Chair Back",
    (0, -1.5, 1.15),
    (0.65, 0.15, 1),
    dark_wood
)

# --------------------------------
# WINDOW
# --------------------------------

window = create_cube(
    "Window Frame",
    (width / 2 - 0.15, 0.8, 2),
    (0.12, 1.8, 2.2),
    gold
)

# --------------------------------
# CAMERA
# --------------------------------

bpy.ops.object.camera_add(
    location=(0, -8, 3.2)
)

camera = bpy.context.object
camera.name = "Gothic Main Camera"

target = Vector((0, 0.4, 1.5))
direction = target - camera.location

camera.rotation_euler = direction.to_track_quat(
    "-Z", "Y"
).to_euler()

camera.data.lens = 32
bpy.context.scene.camera = camera

# --------------------------------
# LIGHTING
# --------------------------------

def create_area_light(name, location, energy, color, size, target):
    bpy.ops.object.light_add(
        type="AREA",
        location=location
    )

    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size

    direction = Vector(target) - light.location

    light.rotation_euler = direction.to_track_quat(
        "-Z", "Y"
    ).to_euler()

create_area_light(
    "Moonlight",
    (3, 1, 3.5),
    450,
    (0.3, 0.45, 1.0),
    4,
    (0, 0, 1)
)

create_area_light(
    "Fireplace Glow",
    (0, 2, 1.8),
    180,
    (1.0, 0.35, 0.08),
    2,
    (0, 0, 1)
)

# --------------------------------
# RENDER SETTINGS
# --------------------------------

scene = bpy.context.scene

scene.render.engine = "BLENDER_EEVEE_NEXT"

scene.render.resolution_x = config["format"]["resolution"][0]
scene.render.resolution_y = config["format"]["resolution"][1]
scene.render.resolution_percentage = 50

scene.render.fps = config["format"]["frame_rate"]

scene.world.color = (0.015, 0.015, 0.025)

print("GOTHIC SCENE GENERATED SUCCESSFULLY")
print("Scene:", config["title"])
