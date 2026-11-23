# CELOS Humanoid

OpenArm V2의 MoveIt 2 경로 계획 및 도달 영역을 분석하는 프로젝트입니다.

## 개발 환경

- CPU i3-1315U, RAM 16GB, Intel 내장 GPU
- Ubuntu 22.04, ROS 2 Humble
- apt 2.4.15 (amd64)
- rosdep 0.26.0

## ROS 패키지 설치

```bash
sudo apt update

sudo apt install -y \
  ros-humble-moveit \
  ros-humble-moveit-setup-assistant \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-rmw-cyclonedds-cpp
```