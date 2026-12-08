"""Collect the lab meeting's existing screenshots and recorded video frames."""

from pathlib import Path
import shutil

import imageio.v2 as imageio


ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
PICTURES = Path("/home/kyubeom/Pictures/Screenshots")
SCREENCASTS = Path("/home/kyubeom/Videos/Screencasts")

for original, name in [
    ("Screenshot from 2026-11-24 15-23-09.png", "rviz_model.png"),
    ("Screenshot from 2026-12-08 16-23-55.png", "mujoco_viewer.png"),
]:
    shutil.copy2(PICTURES / original, ASSETS / name)

for original, name in [
    ("Screencast from 11-24-2026 03:24:34 PM.webm", "screencast_152434"),
    ("Screencast from 11-24-2026 03:25:57 PM.webm", "screencast_152557"),
]:
    with imageio.get_reader(SCREENCASTS / original) as reader:
        fps = reader.get_meta_data()["fps"]
        for seconds in (2, 5):
            imageio.imwrite(ASSETS / f"{name}_{seconds}s.png", reader.get_data(round(fps * seconds)))

source_video = ROOT / "_artifacts/mujoco/openarm_v2_pedestal_demo.mp4"
shutil.copy2(source_video, ASSETS / source_video.name)
with imageio.get_reader(source_video) as reader:
    for name, index in (("demo_home.png", 0), ("demo_motion.png", 180)):
        imageio.imwrite(ASSETS / name, reader.get_data(index))

print(ASSETS)
