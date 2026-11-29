import sys
sys.path.insert(0, "/home/claude/work/tools")
import bl, scene_machine as sm
from mathutils import Vector

out = sys.argv[1]
w, h, samples = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
cam = sys.argv[5] if len(sys.argv) > 5 else "front"

bl.reset()
M = bl.Mats()
sm.build_frame(M)
ob, d = sm.load_block("/home/claude/work/cache/hero_block.npz", mats=sm.clay_mats())
targets = sm.pick_targets(d)
sm.build_arms(M, targets)
sm.lights_studio()
bl.catcher()
if cam == "front":
    bl.camera((0.25, -5.05, 3.7), (0.0, 0.0, 0.50), lens=38)
elif cam == "detail":
    bl.camera((-0.95, -2.75, 2.05), (0.05, -0.05, 0.80), lens=46)
else:
    bl.camera((-3.6, -3.7, 2.4), (0, 0, 0.7), lens=42)
bl.render(out, w, h, samples)
