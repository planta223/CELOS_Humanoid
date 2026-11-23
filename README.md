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


## 디렉터리 구조

```text
CELOS_Humanoid/
├── core/                  # ROS 2 패키지 및 외부 소스
│   └── upstream/          # OpenArm 공식 저장소
├── _colcon/
│   ├── build/
│   ├── install/
│   └── log/
├── _docs/
├── requirements.txt       # 분석용 Python 패키지
└── README.md
```

## ROS 패키지 설치

```bash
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
  git
```

## OpenArm vcs 추가

프로젝트 루트에서 다음 명령어를 실행한다.

```bash
mkdir -p core/upstream
vcs import core/upstream < openarm.repos
```

프로젝트를 새로 복제한 경우 submodule을 내려받는다.

```bash
git submodule update --init --recursive
```

## 소스 의존성 설치

초기 단계에서는 OpenArm 모델과 MoveIt 설정에 필요한 의존성만 설치한다.

```bash
rosdep install \
  --from-paths \
    core/upstream/openarm_description \
    core/upstream/openarm_ros2/openarm_bimanual_moveit_config \
  --ignore-src \
  --rosdistro humble \
  -r -y
```

## 빌드

```bash
colcon --log-base _colcon/log build \
  --base-paths core \
  --build-base _colcon/build \
  --install-base _colcon/install \
  --symlink-install \
  --packages-up-to openarm_bimanual_moveit_config \
  --parallel-workers 2
```

빌드 결과를 현재 터미널에 적용한다.

```bash
source _colcon/install/setup.bash
```

## 실행 검증

OpenArm V2 모델을 RViz2에서 확인한다.

```bash
ros2 launch openarm_description display_openarm.launch.py arm_type:=v2.0
```

모델 표시를 확인한 후 프로세스를 종료하고 MoveIt 2 fake hardware 데모를 실행한다.

```bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0
```

RViz2에서 플래닝 그룹 선택, 경로 생성 및 가상 관절 이동이 정상인지 확인한다.

Gazebo 연동 패키지는 다음 명령으로 확인한다.

```bash
ros2 pkg prefix ros_gz_sim
ros2 pkg prefix gz_ros2_control
```

OpenArm의 Gazebo 물리 시뮬레이션은 RViz2와 fake hardware 검증을 완료한 후 진행한다.
