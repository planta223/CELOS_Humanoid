# CELOS Humanoid

OpenArm V2의 MoveIt 2 경로 계획 및 도달 영역을 분석하는 프로젝트입니다.


# 목표

1. OpenArm V2 모델을 RViz2에 표시한다.
2. MoveIt 2로 목표 End-Effector Pose까지 경로를 생성하고 가상 로봇을 이동한다.
3. IK 기반 도달 가능 영역과 성공률을 분석한다.
4. 모델에 허리 관절이 있는 경우 Whole-Body Planning을 구현한다.
5. `arm_only`와 `arm_torso`의 도달 체적, 충돌 및 토크 여유를 비교한다.


## 개발 환경

- CPU i3-1315U, RAM 16GB, Intel 내장 GPU
- Ubuntu 22.04, ROS 2 Humble
- MoveIt 2
- ros2_control
- RViz2
- Gazebo


## 환경 구축

```bash
# 1. 기본 ROS 패키지 설치
sudo apt update
sudo apt install -y \
  ros-humble-desktop \
  ros-humble-moveit \
  ros-humble-moveit-setup-assistant \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-ros-gz \
  ros-humble-gz-ros2-control \
  ros-humble-rmw-cyclonedds-cpp \
  python3-colcon-common-extensions \
  python3-rosdep \
  python3-vcstool \
  git

# 2. 외부 소스 다운로드
mkdir -p core/upstream
vcs import core/upstream < openarm.repos

# 3. ROS 의존성 설치
rosdep update
rosdep install \
  --from-paths core \
  --ignore-src \
  --rosdistro humble \
  -r -y

# 4. Python 분석 패키지 설치
python3 -m pip install -r requirements.txt

# 5. 빌드
colcon --log-base _colcon/log build \
  --base-paths core \
  --build-base _colcon/build \
  --install-base _colcon/install \
  --symlink-install \
  --packages-up-to openarm_bringup \
  --parallel-workers 2
```


## 빌드 결과 소싱

모든 새 터미널마다 프로젝트 오버레이 환경을 활성화한다.
불편하다면 aliases에 프로젝트 전용 함수를 두는 것을 추천한다.

```bash
source _colcon/install/setup.bash
```


## MuJoCo 환경 구축

공식 OpenArm V2 MJCF는 `core/upstream/openarm_mujoco`에 가져오고,
프로젝트 코드는 `core/src/celos_mujoco`에 둔다. Python 환경은 ROS 2
패키지를 함께 사용할 수 있도록 `--system-site-packages`로 생성한다.

```bash
python3 -m venv --system-site-packages .venvs/mujoco

.venvs/mujoco/bin/python -m pip install "mujoco==3.8.1"
.venvs/mujoco/bin/python -m pip install \
  --no-deps \
  -e core/upstream/openarm_mujoco
.venvs/mujoco/bin/python -m pip install \
  -e "core/src/celos_mujoco[test,record]"
```

환경을 활성화하고 OpenArm V2 pedestal 모델을 검사한다.

```bash
source .venvs/mujoco/bin/activate
celos-mujoco-inspect \
  --scene pedestal-position \
  --names \
  --steps 10
```

지원하는 scene은 다음과 같다.

- `pedestal-position`
- `pedestal-effort`
- `bimanual`

자동 테스트는 다음 명령으로 실행한다.

```bash
python -m pytest core/src/celos_mujoco/tests
```

OpenArm V2 pedestal 동역학 데모를 MP4로 녹화한다.

```bash
celos-mujoco-record \
  --output _artifacts/mujoco/openarm_v2_pedestal_demo.mp4 \
  --duration 10 \
  --fps 30
```
