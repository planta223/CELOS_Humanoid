"""Tests for the OpenArm V2 ROS-to-MuJoCo joint mapping."""

import copy

import pytest

from celos_mujoco import Scene, load_joint_mapping, load_model, validate_joint_mapping


@pytest.mark.parametrize("scene", list(Scene))
def test_joint_mapping_is_valid_for_every_scene(scene: Scene) -> None:
    mapping = load_joint_mapping()
    validate_joint_mapping(mapping, load_model(scene))


def test_mapping_contains_fourteen_unique_arm_joints() -> None:
    mapping = load_joint_mapping()
    joints = [
        joint
        for side in ("left", "right")
        for joint in mapping["arms"][side]["joints"]
    ]
    assert len({joint["ros"] for joint in joints}) == 14
    assert len({joint["mujoco"] for joint in joints}) == 14


def test_unknown_joint_is_rejected() -> None:
    mapping = copy.deepcopy(load_joint_mapping())
    mapping["arms"]["left"]["joints"][0]["mujoco"] = "missing_joint"
    with pytest.raises(ValueError, match="missing_joint"):
        validate_joint_mapping(mapping, load_model(Scene.PEDESTAL_POSITION))
