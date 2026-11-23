# Task 1: OpenArm V2 MoveIt 2 검증 명령

## 1. 프로젝트 환경 활성화

새 터미널마다 프로젝트 오버레이를 소싱한다.

```bash
cd ~/Workspace/CELOS_Humanoid
source _colcon/install/setup.bash
```

## 2. OpenArm V2 모델만 확인

```bash
ros2 launch openarm_description display_openarm.launch.py \
  arm_type:=v2.0
```

RViz2에서 양팔 모델, 관절 슬라이더 및 TF 갱신을 확인한 후 `Ctrl+C`로 종료한다.

## 3. MoveIt 2 fake hardware 데모 실행

```bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py \
  arm_type:=v2.0
```

RViz2에서 다음 항목을 확인한다.

- `left_arm`, `right_arm` 플래닝 그룹 선택
- `home`, `hands_up` 목표 상태 계획
- `Plan` 성공
- `Plan & Execute` 실행 시 가상 관절 이동