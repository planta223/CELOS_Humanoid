"""Tests for loading and stepping official OpenArm V2 scenes."""

import numpy as np
import pytest

from celos_mujoco import Scene, load_model, scene_path, simulate_steps


@pytest.mark.parametrize(
    ("scene", "expected_bodies"),
    [
        (Scene.PEDESTAL_POSITION, 22),
        (Scene.PEDESTAL_EFFORT, 22),
        (Scene.BIMANUAL, 21),
    ],
)
def test_scene_loads_with_expected_dimensions(scene: Scene, expected_bodies: int) -> None:
    assert scene_path(scene).is_file()
    model = load_model(scene)
    assert model.nq == 18
    assert model.nv == 18
    assert model.nu == 16
    assert model.njnt == 18
    assert model.nbody == expected_bodies


@pytest.mark.parametrize("scene", list(Scene))
def test_scene_remains_finite_after_ten_steps(scene: Scene) -> None:
    _, data = simulate_steps(scene, 10)
    assert np.isfinite(data.qpos).all()
    assert np.isfinite(data.qvel).all()


def test_negative_step_count_is_rejected() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        simulate_steps(Scene.PEDESTAL_POSITION, -1)
