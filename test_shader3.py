"""Test: reproduce the greenhouse setup more closely -- add EditorCamera + Sky."""

from panda3d.core import load_prc_file_data

# Let shader errors through so we can see them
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

# A few colored cubes
Entity(model='cube', color=color.red, position=(0, 0, 0), scale=2)
Entity(model='cube', color=color.blue, position=(3, 0, 0), scale=1)
Entity(model='cube', color=color.green, position=(-3, 0, 0), scale=1.5)

# Floor
Entity(model='plane', color=color.gray, scale=20, position=(0, -1, 0))

# Lighting -- same as greenhouse
dl = DirectionalLight(shadows=False)
dl.look_at(Vec3(1, -1, -0.5))
AmbientLight(color=color.hsv(0, 0, 0.38))

# Sky -- same as greenhouse
Sky(color=color.hsv(210, 0.15, 0.92))

# EditorCamera -- same as greenhouse
ec = EditorCamera()
camera.position = (10, 8, 10)
camera.look_at(Vec3(0, 0, 0))

def check():
    print("--- Taking screenshot ---")
    from panda3d.core import Filename
    result = base.win.save_screenshot(Filename("test_shot3.png"))
    print(f"Screenshot saved: {result}")
    import sys; sys.exit(0)

invoke(check, delay=3)
app.run()
