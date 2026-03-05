"""Minimal test: render a single colored cube with the GLSL 120 shader patch.
Uses a proper screenshot approach."""

from panda3d.core import load_prc_file_data

# Remove the fatal suppression so we can see shader errors
# load_prc_file_data("", "notify-level-glgsg fatal")

_VERT_120 = '''\
#version 120
uniform mat4 p3d_ModelViewProjectionMatrix;
attribute vec4 p3d_Vertex;
attribute vec2 p3d_MultiTexCoord0;
varying vec2 uvs;
uniform vec2 texture_scale;
uniform vec2 texture_offset;
attribute vec4 p3d_Color;
varying vec4 vertex_color;

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uvs = (p3d_MultiTexCoord0 * texture_scale) + texture_offset;
    vertex_color = p3d_Color;
}
'''

_FRAG_120 = '''\
#version 120
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
varying vec2 uvs;
varying vec4 vertex_color;

void main() {
    gl_FragColor = texture2D(p3d_Texture0, uvs) * p3d_ColorScale * vertex_color;
}
'''

from ursina.shaders.unlit_shader import unlit_shader
from ursina.shaders.unlit_with_fog_shader import unlit_with_fog_shader

for _shdr in (unlit_shader, unlit_with_fog_shader):
    _shdr.vertex = _VERT_120
    _shdr.fragment = _FRAG_120
    _shdr.compiled = False

from ursina import *

app = Ursina(borderless=False, size=(800, 600))

# A simple colored cube
cube = Entity(model='cube', color=color.red, position=(0, 0, 0), scale=2)

# Move camera back to see the cube
camera.position = (0, 2, -8)
camera.look_at(Vec3(0, 0, 0))

def check():
    print("--- Taking screenshot ---")
    print(f"Camera pos: {camera.position}")
    print(f"Cube pos: {cube.position}")
    print(f"Cube color: {cube.color}")
    print(f"Cube shader: {cube.shader}")
    print(f"Cube visible: {cube.visible}")
    # Try using Panda3D's method directly
    from panda3d.core import Filename
    result = base.win.save_screenshot(Filename("test_shot2.png"))
    print(f"Screenshot saved: {result}")
    import sys; sys.exit(0)

invoke(check, delay=3)
app.run()
