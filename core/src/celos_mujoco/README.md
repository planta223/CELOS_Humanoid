# celos_mujoco

ROS-independent MuJoCo loading, inspection, and validation tools for the
OpenArm V2 model used by CELOS Humanoid.

## Inspect a scene

```bash
source .venvs/mujoco/bin/activate
celos-mujoco-inspect --scene pedestal-position --names --steps 10
```

Available scenes are `pedestal-position`, `pedestal-effort`, and `bimanual`.

## Test

```bash
python -m pytest core/src/celos_mujoco/tests
```

## Record the dynamics demo

The recording starts from the official `home` keyframe and applies smooth,
mirrored position targets to both arms and grippers.

```bash
celos-mujoco-record \
  --output _artifacts/mujoco/openarm_v2_pedestal_demo.mp4 \
  --duration 10 \
  --fps 30
```
