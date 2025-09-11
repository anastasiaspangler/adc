# blender_rpc_server.py
import bpy, threading
from math import tau
from xmlrpc.server import SimpleXMLRPCServer
from http.server import HTTPServer, BaseHTTPRequestHandler
HOST, PORT = "127.0.0.1", 8000
HEALTH_PORT = 8080

def look_at(object_name):
  cam = bpy.context.scene.camera
  if not cam:
    return False
  t = bpy.data.objects.get(object_name)
  if not t:
    return False
  c = cam.constraints.get("rpc_track_to") or cam.constraints.new('TRACK_TO')
  c.name = "rpc_track_to"
  c.target = t
  c.track_axis = 'TRACK_NEGATIVE_Z'
  c.up_axis = 'UP_Y'
  return True

def zoom_out(scale):
  cam = bpy.context.scene.camera
  if not cam:
    return False
  s = float(scale)
  d = cam.data
  if d.type == 'ORTHO':
    d.ortho_scale *= s
  else:
    d.lens /= s
  return True

def list_objects():
  return tuple(o.name for o in bpy.context.scene.objects)

def import_glb(filename):
  before = set(o.name for o in bpy.data.objects)
  bpy.ops.import_scene.gltf(filepath=str(filename))
  after = set(o.name for o in bpy.data.objects)
  return tuple(sorted(after - before))

def resize(object_name, scale):
  o = bpy.data.objects.get(str(object_name))
  if not o:
    return False
  s = float(scale)
  o.scale = (o.scale[0]*s, o.scale[1]*s, o.scale[2]*s)
  return True

def spin_object(obj_name, axis='Z', frames=120, start=1, loop=True):
  obj = bpy.data.objects.get(str(obj_name))
  if not obj:
    return False
  obj.rotation_euler = (0.0, 0.0, 0.0)
  obj.keyframe_insert(data_path="rotation_euler", frame=int(start))
  rot = [0.0, 0.0, 0.0]
  idx = {'X':0,'Y':1,'Z':2}[str(axis).upper()]
  rot[idx] = tau
  obj.rotation_euler = rot
  obj.keyframe_insert(data_path="rotation_euler", frame=int(start)+int(frames))
  obj.animation_data_create()
  act = obj.animation_data.action
  if act is None:
    act = bpy.data.actions.new(name=f"{obj.name}_Spin")
    obj.animation_data.action = act
  for fc in act.fcurves:
    if fc.data_path == "rotation_euler":
      fc.extrapolation = 'LINEAR' if bool(loop) else 'CONSTANT'
  bpy.context.scene.frame_start = int(start)
  bpy.context.scene.frame_end = int(start) + int(frames)
  return True

def spin_via_parent(obj_name, axis='Z', frames=120, start=1, loop=True):
  obj = bpy.data.objects.get(str(obj_name))
  if not obj:
    return False
  parent_name = f"{obj.name}_SpinEmpty"
  empty = bpy.data.objects.get(parent_name)
  if not empty:
    empty = bpy.data.objects.new(parent_name, None)
    bpy.context.scene.collection.objects.link(empty)
    empty.location = obj.matrix_world.translation
  obj.parent = empty
  obj.matrix_parent_inverse = empty.matrix_world.inverted()
  empty.animation_data_clear()
  empty.rotation_euler = (0.0, 0.0, 0.0)
  empty.keyframe_insert("rotation_euler", frame=int(start))
  idx = {'X':0,'Y':1,'Z':2}[str(axis).upper()]
  rot = list(empty.rotation_euler)
  rot[idx] += tau
  empty.rotation_euler = rot
  empty.keyframe_insert("rotation_euler", frame=int(start)+int(frames))
  empty.animation_data_create()
  act = empty.animation_data.action
  for fc in act.fcurves:
    if fc.data_path == "rotation_euler":
      fc.extrapolation = 'LINEAR' if bool(loop) else 'CONSTANT'
  bpy.context.scene.frame_start = int(start)
  bpy.context.scene.frame_end = int(start) + int(frames)
  return True

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status": "ok"}')
        else:
            self.send_response(404)
            self.end_headers()

def start():
  # Start RPC server
  srv = SimpleXMLRPCServer((HOST, PORT), allow_none=True, logRequests=False)
  srv.register_function(list_objects, "list_objects")
  srv.register_function(look_at, "look_at")
  srv.register_function(zoom_out, "zoom_out")
  srv.register_function(import_glb, "import_glb")
  srv.register_function(resize, "resize")
  srv.register_function(spin_object, "spin_object")
  srv.register_function(spin_via_parent, "spin_via_parent")
  threading.Thread(target=srv.serve_forever, daemon=True).start()
  
  # Start health server
  health_server = HTTPServer(("127.0.0.1", HEALTH_PORT), HealthHandler)
  threading.Thread(target=health_server.serve_forever, daemon=True).start()

start()
print(f"RPC ready on {HOST}:{PORT}")
print(f"Health check ready on 127.0.0.1:{HEALTH_PORT}")
