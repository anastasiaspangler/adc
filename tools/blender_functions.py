# blender_client.py
import os
import socket
import xmlrpc.client
from typing import List, Tuple

# Config
BLENDER_RPC_HOST = os.getenv("BLENDER_RPC_HOST", "127.0.0.1")
BLENDER_RPC_PORT = int(os.getenv("BLENDER_RPC_PORT", "8000"))
BLENDER_RPC_URL = f"http://{BLENDER_RPC_HOST}:{BLENDER_RPC_PORT}"
socket.setdefaulttimeout(float(os.getenv("BLENDER_RPC_TIMEOUT", "5.0")))

_proxy: xmlrpc.client.ServerProxy | None = None


def _proxy_obj() -> xmlrpc.client.ServerProxy:
  global _proxy
  if _proxy is None:
    _proxy = xmlrpc.client.ServerProxy(
      BLENDER_RPC_URL, allow_none=True
    )
  return _proxy


def get_scene_objects() -> list:
  """
  Query the Blender proxy server to get the scene objects
  Args: None
  Returns:
      list: scene objects
  """
  print("Getting scene objects")
  proxy = _proxy_obj()
  return list(proxy.list_objects())


def camera_look_at(object_name: str) -> bool:
  """
  Point the active camera at the named object
  Args:
      object_name (str): target object
  Returns:
      bool: success
  """
  print(f"Camera look_at -> {object_name}")
  proxy = _proxy_obj()
  return bool(proxy.look_at(object_name))


def camera_zoom_out(scale: float) -> bool:
  """
  Zoom out the active camera by scale (>1 zooms out)
  Args:
      scale (float): zoom multiplier
  Returns:
      bool: success
  """
  print(f"Camera zoom_out -> {scale}")
  proxy = _proxy_obj()
  return bool(proxy.zoom_out(float(scale)))


def glb_import(filename: str) -> List[str]:
  """
  Import a .glb/.gltf file and return new object names
  Args:
      filename (str): path to glb/gltf
  Returns:
      list[str]: new object names
  """
  print(f"Import GLB -> {filename}")
  proxy = _proxy_obj()
  objs: Tuple[str, ...] = proxy.import_glb(filename)
  return list(objs)


def object_resize(scale: float, name:str) -> bool:
  """
  Resize selected or active object by scale
  Args:
      scale (float): multiplier (e.g., 1.2 makes 20% bigger)
      name (str): object name
  Returns:
      bool: success
  """
  print(f"Resizing {name} -> {scale}")
  proxy = _proxy_obj()
  return bool(proxy.resize(name, float(scale)))


# Optional: simple CLI test
if __name__ == "__main__":
  try:
    print("RPC URL:", BLENDER_RPC_URL)
    print("Objects:", get_scene_objects())
  except Exception as e:
    print("RPC error:", repr(e))

def object_spin(obj_name: str, axis: str = 'Z', frames: int = 120, start: int = 1, loop: bool = True) -> bool:
  """
  Spin an object around a chosen axis.
  Args:
      obj_name (str): name of the object
      axis (str): axis of rotation ('X','Y','Z')
      frames (int): number of frames for one full rotation
      start (int): starting frame
      loop (bool): whether the spin loops
  Returns:
      bool: success
  """
  print(f"Spin {obj_name} axis={axis} frames={frames} start={start} loop={loop}")
  proxy = _proxy_obj()
  return bool(proxy.spin_object(str(obj_name), str(axis), int(frames), int(start), bool(loop)))


def object_spin_via_parent(obj_name: str, axis: str = 'Z', frames: int = 120, start: int = 1, loop: bool = True) -> bool:
  """
  Spin an object via an empty parent around a chosen axis.
  Args:
      obj_name (str): name of the object
      axis (str): axis of rotation ('X','Y','Z')
      frames (int): number of frames for one full rotation
      start (int): starting frame
      loop (bool): whether the spin loops
  Returns:
      bool: success
  """
  print(f"Spin via parent {obj_name} axis={axis} frames={frames} start={start} loop={loop}")
  proxy = _proxy_obj()
  return bool(proxy.spin_via_parent(str(obj_name), str(axis), int(frames), int(start), bool(loop)))

