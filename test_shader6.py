"""Test: Use scene.setShaderOff() to force fixed-function pipeline."""

from ursina import *

app = Ursina(borderless=False, size=(800, 600))

# Force all scene children to use fixed-function pipeline
scene.setShaderOff(1000)

# A few colored cubes
Entity(model='cube', color=color.red, position=(0, 0, 0), scale=2)
Entity(model='cube', color=color.blue, position=(3, 0, 0), scale=1)
Entity(model='cube', color=color.green, position=(-3, 0, 0), scale=1.5)

# Floor
Entity(model='plane', color=color.gray, scale=20, position=(0, -1, 0))

# Lighting
dl = DirectionalLight(shadows=False)
dl.look_at(Vec3(1, -1, -0.5))
AmbientLight(color=color.hsv(0, 0, 0.38))

# Sky
Sky(color=color.hsv(210, 0.15, 0.92))

# EditorCamera
ec = EditorCamera()
camera.position = (10, 8, 10)
camera.look_at(Vec3(0, 0, 0))

def check():
    from panda3d.core import Filename
    result = base.win.save_screenshot(Filename("test_shot6.png"))
    print(f"Screenshot saved: {result}")
    import sys; sys.exit(0)

invoke(check, delay=3)
app.run()
