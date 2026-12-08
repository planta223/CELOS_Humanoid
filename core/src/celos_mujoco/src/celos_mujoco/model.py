"""Load and inspect the official OpenArm V2 MuJoCo scenes."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

import mujoco
import numpy as np
from openarm_mujoco.v2 import asset_path


class Scene(str, Enum):
    """Supported official OpenArm V2 scenes."""

    PEDESTAL_POSITION = "pedestal-position"
    PEDESTAL_EFFORT = "pedestal-effort"
    BIMANUAL = "bimanual"


_SCENE_PATHS = {
    Scene.PEDESTAL_POSITION: "pedestal/pedestal.xml",
    Scene.PEDESTAL_EFFORT: "pedestal/pedestal_effort.xml",
    Scene.BIMANUAL: "bimanual/bimanual.xml",
}


def _as_scene(scene: Scene | str) -> Scene:
    if isinstance(scene, Scene):
        return scene
    try:
        return Scene(scene)
    except ValueError as exc:
        choices = ", ".join(item.value for item in Scene)
        raise ValueError(f"Unknown scene {scene!r}; choose one of: {choices}") from exc


def scene_path(scene: Scene | str) -> Path:
    """Resolve an official scene to an absolute MJCF path."""

    selected = _as_scene(scene)
    path = Path(asset_path(_SCENE_PATHS[selected])).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"MuJoCo scene not found: {path}")
    return path


def load_model(scene: Scene | str) -> mujoco.MjModel:
    """Compile and return an official OpenArm V2 MuJoCo model."""

    return mujoco.MjModel.from_xml_path(str(scene_path(scene)))


def object_names(
    model: mujoco.MjModel, object_type: mujoco.mjtObj, count: int
) -> list[str]:
    """Return all non-empty names for one MuJoCo object type."""

    return [
        name
        for index in range(count)
        if (name := mujoco.mj_id2name(model, object_type, index)) is not None
    ]


def summarize_model(scene: Scene | str, model: mujoco.MjModel) -> dict[str, Any]:
    """Build a JSON-serializable model summary."""

    selected = _as_scene(scene)
    return {
        "scene": selected.value,
        "path": str(scene_path(selected)),
        "dimensions": {
            "nq": model.nq,
            "nv": model.nv,
            "nu": model.nu,
            "njnt": model.njnt,
            "nbody": model.nbody,
            "nsite": model.nsite,
            "ngeom": model.ngeom,
        },
        "names": {
            "joints": object_names(model, mujoco.mjtObj.mjOBJ_JOINT, model.njnt),
            "actuators": object_names(
                model, mujoco.mjtObj.mjOBJ_ACTUATOR, model.nu
            ),
            "bodies": object_names(model, mujoco.mjtObj.mjOBJ_BODY, model.nbody),
            "sites": object_names(model, mujoco.mjtObj.mjOBJ_SITE, model.nsite),
        },
    }


def simulate_steps(
    scene: Scene | str, steps: int
) -> tuple[mujoco.MjModel, mujoco.MjData]:
    """Run a small headless simulation and reject non-finite state."""

    if steps < 0:
        raise ValueError("steps must be non-negative")

    model = load_model(scene)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    for _ in range(steps):
        mujoco.mj_step(model, data)

    if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all():
        raise RuntimeError(f"Non-finite simulation state after {steps} steps")
    return model, data
