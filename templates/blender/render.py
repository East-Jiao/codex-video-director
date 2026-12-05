"""Create an editable Blender 4.5+ scene and render the requested IR frame range."""
import json
from math import radians
from pathlib import Path
import sys

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Vector


def world_position(vector):
    x, y, z = vector
    return x, -z, y


def rgba(hex_color):
    def linear(n):
        return n / 12.92 if n <= 0.04045 else ((n + 0.055) / 1.055) ** 2.4
    return (*[linear(int(hex_color[i:i + 2], 16) / 255) for i in (1, 3, 5)], 1)


def set_environment(scene, color):
    scene.world = bpy.data.worlds.new("IR world")
    scene.world.use_nodes = True
    nodes, links = scene.world.node_tree.nodes, scene.world.node_tree.links
    ambient = nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.7, 0.7, 0.7, 1)
    ambient.inputs["Strength"].default_value = 0.35
    backdrop = nodes.new("ShaderNodeBackground")
    backdrop.inputs["Color"].default_value = rgba(color)
    mix = nodes.new("ShaderNodeMixShader")
    ray = nodes.new("ShaderNodeLightPath")
    links.new(ray.outputs["Is Camera Ray"], mix.inputs[0])
    links.new(ambient.outputs[0], mix.inputs[1])
    links.new(backdrop.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes.get("World Output").inputs["Surface"])


def create_mesh(node):
    if node["kind"] == "box":
        bpy.ops.mesh.primitive_cube_add(size=node["size"])
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, radius=node["size"] / 2)
    obj = bpy.context.object
    obj.name = node["id"]
    obj.location = world_position(node["position"])
    obj.rotation_euler.z = node.get("rotationY", 0)
    if node["kind"] == "sphere":
        for face in obj.data.polygons:
            face.use_smooth = True
    material = bpy.data.materials.new(node["id"])
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba(node["color"])
    shader.inputs["Roughness"].default_value = node.get("roughness", 0.5)
    shader.inputs["Metallic"].default_value = node.get("metalness", 0)
    material.diffuse_color = rgba(node["color"])
    obj.data.materials.append(material)
    return obj


def add_track(obj, track):
    path, axis, sign = {
        "x": ("location", 0, 1), "y": ("location", 2, 1),
        "z": ("location", 1, -1), "rotationY": ("rotation_euler", 2, 1),
    }[track["property"]]
    for key in track["keys"]:
        getattr(obj, path)[axis] = sign * key["value"]
        obj.keyframe_insert(data_path=path, index=axis, frame=key["frame"] + 1)
    animation = obj.animation_data
    channelbag = action_get_channelbag_for_slot(animation.action, animation.action_slot)
    curve = channelbag.fcurves.find(path, index=axis)
    curve.extrapolation = "CONSTANT"
    points = list(curve.keyframe_points)
    for key, left, right in zip(track["keys"], points, points[1:]):
        easing = key.get("easing", "linear")
        left.interpolation = {"hold": "CONSTANT", "linear": "LINEAR", "smoothstep": "BEZIER"}[easing]
        if easing == "smoothstep":
            third = (right.co.x - left.co.x) / 3
            left.handle_right_type = right.handle_left_type = "FREE"
            left.handle_right = (left.co.x + third, left.co.y)
            right.handle_left = (right.co.x - third, right.co.y)
    curve.update()


def main():
    props_path, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
    props = json.loads(props_path.read_text(encoding="utf-8"))
    ir = props["scene"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = props["canvas"]["width"]
    scene.render.resolution_y = props["canvas"]["height"]
    scene.render.resolution_percentage = 100
    scene.render.fps = round(props["timebase"]["numerator"] / props["timebase"]["denominator"])
    scene.render.fps_base = scene.render.fps * props["timebase"]["denominator"] / props["timebase"]["numerator"]
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = "//frames/frame-"
    scene.frame_start = 1
    scene.frame_end = ir["durationFrames"]
    set_environment(scene, ir["background"])

    bpy.ops.object.camera_add(location=world_position(ir["camera"]["position"]))
    scene.camera = bpy.context.object
    direction = Vector(world_position(ir["camera"]["target"])) - scene.camera.location
    scene.camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.sensor_fit = "VERTICAL"
    scene.camera.data.angle_y = radians(ir["camera"]["fovY"])
    scene.camera.data.clip_start = 0.01
    scene.camera.data.clip_end = 1000

    bpy.ops.object.light_add(type="POINT", location=world_position(ir["light"]["position"]))
    bpy.context.object.data.energy = ir["light"]["intensity"] * 80
    meshes = {node["id"]: create_mesh(node) for node in ir["nodes"]}
    for track in props["animations"]:
        add_track(meshes[track["nodeId"]], track)

    scene.frame_set(props["sourceInFrame"] + 1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "scene.blend"))
    for index in range(props["durationFrames"]):
        scene.frame_set(props["sourceInFrame"] + index + 1)
        scene.render.filepath = str(output / "frames" / f"frame-{index:08d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
