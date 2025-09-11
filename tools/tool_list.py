from tools.blender_functions import *
from tools.testing_functions import *
from tools.arduino_functions import *

def tool_list():
    available_tools = {'is_odd': is_odd,
                       'add_two_numbers': add_two_numbers,
                       'square_a_number': square_a_number,
                       'get_scene_objects': get_scene_objects,
                       'object_resize': object_resize,
                       'glb_import': glb_import,
                       'camera_look_at': camera_look_at,
                       'camera_zoom_out': camera_zoom_out,
                       'object_spin_via_parent': object_spin_via_parent
                       }
    return available_tools