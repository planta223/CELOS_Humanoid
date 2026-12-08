"""Load and validate the ROS-to-MuJoCo OpenArm V2 joint map."""

from __future__ import annotations

import sysconfig
from pathlib import Path
from typing import Any

import mujoco
import yaml


def default_mapping_path() -> Path:
    """Resolve the mapping from a source checkout or an installed package."""

    source_path = Path(__file__).resolve().parents[2] / "config" / "openarm_v2.yaml"
    if source_path.is_file():
        return source_path

    installed_path = (
        Path(sysconfig.get_path("data"))
        / "share"
        / "celos_mujoco"
        / "config"
        / "openarm_v2.yaml"
    )
    if installed_path.is_file():
        return installed_path
    raise FileNotFoundError("Could not find config/openarm_v2.yaml")


def load_joint_mapping(path: str | Path | None = None) -> dict[str, Any]:
    """Load the OpenArm V2 mapping YAML."""

    mapping_path = Path(path) if path is not None else default_mapping_path()
    with mapping_path.open(encoding="utf-8") as stream:
        mapping = yaml.safe_load(stream)
    if not isinstance(mapping, dict):
        raise ValueError(f"Mapping must contain a YAML object: {mapping_path}")
    return mapping


def _name_set(model: mujoco.MjModel, object_type: mujoco.mjtObj, count: int) -> set[str]:
    return {
        name
        for index in range(count)
        if (name := mujoco.mj_id2name(model, object_type, index)) is not None
    }


def validate_joint_mapping(mapping: dict[str, Any], model: mujoco.MjModel) -> None:
    """Raise ValueError if mapped joints, actuators, or sites are invalid."""

    errors: list[str] = []
    arms = mapping.get("arms")
    if not isinstance(arms, dict):
        raise ValueError("Mapping must define an 'arms' object")

    joint_names = _name_set(model, mujoco.mjtObj.mjOBJ_JOINT, model.njnt)
    actuator_names = _name_set(model, mujoco.mjtObj.mjOBJ_ACTUATOR, model.nu)
    site_names = _name_set(model, mujoco.mjtObj.mjOBJ_SITE, model.nsite)
    mapped_ros: list[str] = []
    mapped_mujoco: list[str] = []

    for side in ("left", "right"):
        arm = arms.get(side)
        if not isinstance(arm, dict):
            errors.append(f"missing arms.{side}")
            continue

        site = arm.get("end_effector_site")
        if site not in site_names:
            errors.append(f"unknown {side} end-effector site: {site!r}")

        joints = arm.get("joints")
        if not isinstance(joints, list) or len(joints) != 7:
            errors.append(f"arms.{side}.joints must contain exactly 7 entries")
            continue

        for index, entry in enumerate(joints, start=1):
            if not isinstance(entry, dict):
                errors.append(f"arms.{side}.joints[{index}] must be an object")
                continue
            ros_name = entry.get("ros")
            mujoco_name = entry.get("mujoco")
            actuator = entry.get("actuator")
            if not isinstance(ros_name, str):
                errors.append(f"invalid ROS joint name at {side} joint {index}")
            else:
                mapped_ros.append(ros_name)
            if mujoco_name not in joint_names:
                errors.append(f"unknown MuJoCo joint: {mujoco_name!r}")
            elif isinstance(mujoco_name, str):
                mapped_mujoco.append(mujoco_name)
            if actuator not in actuator_names:
                errors.append(f"unknown actuator: {actuator!r}")
            if entry.get("sign") not in (-1, -1.0, 1, 1.0):
                errors.append(f"sign must be +1 or -1 for {mujoco_name!r}")
            if not isinstance(entry.get("offset"), (int, float)):
                errors.append(f"offset must be numeric for {mujoco_name!r}")

        gripper = arm.get("gripper")
        if not isinstance(gripper, dict):
            errors.append(f"missing arms.{side}.gripper")
        else:
            for key in ("drive_joint", "follower_joint"):
                if gripper.get(key) not in joint_names:
                    errors.append(f"unknown {side} gripper {key}: {gripper.get(key)!r}")
            if gripper.get("actuator") not in actuator_names:
                errors.append(
                    f"unknown {side} gripper actuator: {gripper.get('actuator')!r}"
                )

    if len(mapped_ros) != len(set(mapped_ros)):
        errors.append("ROS joint names must be unique")
    if len(mapped_mujoco) != len(set(mapped_mujoco)):
        errors.append("MuJoCo joint names must be unique")
    if errors:
        raise ValueError("Invalid OpenArm V2 mapping:\n- " + "\n- ".join(errors))
