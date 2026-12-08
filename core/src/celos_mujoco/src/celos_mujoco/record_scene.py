"""Record a deterministic OpenArm V2 pedestal dynamics demonstration."""

from __future__ import annotations

import argparse
import math
from collections.abc import Sequence
from pathlib import Path

import imageio.v2 as imageio
import mujoco
import numpy as np

from .model import Scene, load_model


def _actuator_id(model: mujoco.MjModel, name: str) -> int:
    actuator_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, name)
    if actuator_id < 0:
        raise ValueError(f"Actuator not found: {name}")
    return actuator_id


def reset_home(model: mujoco.MjModel, data: mujoco.MjData) -> np.ndarray:
    """Reset the official home keyframe and return its control vector."""

    key_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, "home")
    if key_id < 0:
        raise ValueError("The selected scene does not define a 'home' keyframe")
    mujoco.mj_resetDataKeyframe(model, data, key_id)
    mujoco.mj_forward(model, data)
    return data.ctrl.copy()


def demo_control(
    model: mujoco.MjModel,
    home_control: np.ndarray,
    time_seconds: float,
    duration_seconds: float,
) -> np.ndarray:
    """Generate smooth, mirrored, joint-safe position targets."""

    control = home_control.copy()
    margin = 1.0
    active_duration = max(duration_seconds - 2.0 * margin, 0.001)
    normalized = np.clip((time_seconds - margin) / active_duration, 0.0, 1.0)
    envelope = math.sin(math.pi * normalized) ** 2
    wave = math.sin(2.0 * math.pi * 0.35 * max(time_seconds - margin, 0.0))
    wave_slow = math.sin(2.0 * math.pi * 0.20 * max(time_seconds - margin, 0.0))
    gripper_wave = 0.5 * (
        1.0 - math.cos(2.0 * math.pi * 0.25 * max(time_seconds - margin, 0.0))
    )

    mirrored_targets = {
        "left_joint1_ctrl": 0.50 * envelope * wave_slow,
        "right_joint1_ctrl": -0.50 * envelope * wave_slow,
        "left_joint2_ctrl": -0.35 * envelope * gripper_wave,
        "right_joint2_ctrl": 0.35 * envelope * gripper_wave,
        "left_joint3_ctrl": 0.60 * envelope * wave,
        "right_joint3_ctrl": -0.60 * envelope * wave,
        "left_joint4_ctrl": 0.32 * envelope * wave_slow,
        "right_joint4_ctrl": 0.32 * envelope * wave_slow,
        "left_joint6_ctrl": 0.25 * envelope * wave,
        "right_joint6_ctrl": -0.25 * envelope * wave,
        "left_finger1_ctrl": 0.35 * envelope * gripper_wave,
        "right_finger1_ctrl": -0.35 * envelope * gripper_wave,
    }
    for name, offset in mirrored_targets.items():
        actuator_id = _actuator_id(model, name)
        control[actuator_id] = home_control[actuator_id] + offset

    limited = model.actuator_ctrllimited.astype(bool)
    control[limited] = np.clip(
        control[limited],
        model.actuator_ctrlrange[limited, 0],
        model.actuator_ctrlrange[limited, 1],
    )
    return control


def record_demo(
    output: Path,
    duration_seconds: float = 10.0,
    fps: int = 30,
    width: int = 640,
    height: int = 480,
) -> int:
    """Simulate and record the position-controlled pedestal scene."""

    if duration_seconds <= 2.0:
        raise ValueError("duration_seconds must be greater than 2")
    if fps <= 0 or width <= 0 or height <= 0:
        raise ValueError("fps, width, and height must be positive")

    model = load_model(Scene.PEDESTAL_POSITION)
    data = mujoco.MjData(model)
    home_control = reset_home(model, data)

    model.vis.global_.offwidth = width
    model.vis.global_.offheight = height
    camera = mujoco.MjvCamera()
    camera.type = mujoco.mjtCamera.mjCAMERA_FREE
    camera.lookat[:] = model.stat.center
    camera.distance = model.stat.extent * 0.85
    camera.azimuth = 135.0
    camera.elevation = -18.0

    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    frame_count = int(round(duration_seconds * fps))

    with mujoco.Renderer(model, height=height, width=width) as renderer:
        with imageio.get_writer(
            output,
            fps=fps,
            codec="libx264",
            quality=8,
            macro_block_size=None,
        ) as writer:
            for frame_index in range(frame_count):
                target_time = frame_index / fps
                while data.time + 0.5 * model.opt.timestep < target_time:
                    data.ctrl[:] = demo_control(
                        model, home_control, data.time, duration_seconds
                    )
                    mujoco.mj_step(model, data)
                renderer.update_scene(data, camera=camera)
                writer.append_data(renderer.render())

    if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all():
        raise RuntimeError("The recorded simulation ended with non-finite state")
    return frame_count


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("_artifacts/mujoco/openarm_v2_pedestal_demo.mp4"),
    )
    parser.add_argument("--duration", type=float, default=10.0)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=480)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Record the demo selected by command-line arguments."""

    args = _parser().parse_args(argv)
    frame_count = record_demo(
        output=args.output,
        duration_seconds=args.duration,
        fps=args.fps,
        width=args.width,
        height=args.height,
    )
    print(f"recorded {frame_count} frames: {args.output.expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
