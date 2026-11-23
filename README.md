# CELOS Humanoid

Ubuntu 22.04와 ROS 2 Humble에서 OpenArm V2의 MoveIt 2 경로 계획 및 도달 영역을 분석하는 프로젝트입니다.

## 개발 환경

- ROS 2 Humble 네이티브 설치
- 전용 colcon 오버레이 워크스페이스
- RViz2, MoveIt 2, fake hardware 우선 사용
- Python 가상환경은 분석 도구에만 선택적으로 사용

## 빌드

```bash
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

분석용 Python 패키지는 필요할 때 `pip install -r requirements.txt`로 설치합니다.

