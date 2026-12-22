"""Reusable perspective fit utilities for Blender 3.6+. No project geometry or paths.
Supply evaluated subject objects, a view direction (subject toward camera), and
a normalized safe-frame margin. For a close-up supply only intended objects.
Hair outside mesh bounds is handled by the caller's explicit padding (BU).
"""
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def evaluated_bounds(objects, depsgraph, padding=0.0):
    """World-space oriented box corners, expanded conservatively in object space."""
    points = []
    for obj in objects:
        if obj.hide_render or obj.type not in {'MESH','CURVE','SURFACE','META','FONT'}:
            continue
        ev = obj.evaluated_get(depsgraph)
        corners = [Vector(p) for p in ev.bound_box]
        if all(p == Vector((-1,-1,-1)) for p in corners):
            continue
        center = sum(corners, Vector())/8.0
        for p in corners:
            p = Vector([p[i] + (padding/max(ev.matrix_world.to_scale()[i],1e-6)) * (1 if p[i]>=center[i] else -1) for i in range(3)])
            points.append(ev.matrix_world @ p)
    if not points:
        raise ValueError('No evaluated subject bounds')
    return points

def bounds_center(points):
    return Vector([(min(p[i] for p in points)+max(p[i] for p in points))/2 for i in range(3)])

def fit_distance(scene, camera, points, target, direction, margin=.10, minimum=0.0):
    """Symmetric centered camera, no lens shift. Return minimal distance and quaternion.
    Fit uses perspective per-point depth, not a sphere approximation."""
    if camera.data.type != 'PERSP' or camera.data.shift_x or camera.data.shift_y:
        raise ValueError('Use an unshifted perspective camera')
    if not 0 <= margin < .5:
        raise ValueError('Invalid safe margin')
    direction = Vector(direction).normalized()
    rotation = (-direction).to_track_quat('-Z','Y')
    inverse = rotation.inverted()
    frame = camera.data.view_frame(scene=scene)
    sx = min(abs(v.x/v.z) for v in frame)*(1-2*margin)
    sy = min(abs(v.y/v.z) for v in frame)*(1-2*margin)
    required = minimum
    for p in points:
        q = inverse @ (p-target)
        required = max(required,q.z+abs(q.x)/sx,q.z+abs(q.y)/sy,q.z+camera.data.clip_start)
    return required,rotation

def screen_extents(scene, camera, points):
    uv=[world_to_camera_view(scene,camera,p) for p in points]
    return (min(p.x for p in uv),max(p.x for p in uv),min(p.y for p in uv),max(p.y for p in uv),min(p.z for p in uv))
