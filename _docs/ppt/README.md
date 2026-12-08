# OpenArm V2 MuJoCo 랩미팅

`CELOS_OpenArm_V2_MuJoCo_LabMeeting.pptx`는 흰색 배경의 16:9, 5장 발표 자료다.
`CELOS_OpenArm_V2_MuJoCo_LabMeeting.pdf`는 정적 검토용이며 동영상은 재생되지 않는다.

1. 지난 진행 상황과 이번 MuJoCo 임포트 목표
2. MoveIt fake hardware와 MuJoCo의 역할 비교
3. 공식 OpenArm V2 MJCF 임포트 결과
4. 중력 하에서 양팔 위치 제어 데모 — 10초 MP4 내장
5. 완료 범위와 다음 단계인 URDF–MJCF FK 정합성 검증

## 발표

- PowerPoint 슬라이드 쇼에서 4번 슬라이드의 영상 영역을 클릭해 재생한다.
- 영상 원본은 PPTX 안에 포함되어 있다. PPTX만 복사해도 미디어가 함께 이동한다.
- 별도 재생용 원본은 `assets/openarm_v2_pedestal_demo.mp4`에 있다.
- 발표자 노트에 각 장의 설명, 매체 출처, 현재 검증 범위를 기록했다.
- 사용 글꼴은 `Noto Sans CJK KR`이다.
- `preview/slide-1.png`부터 `slide-5.png`는 PDF에서 렌더링한 검토 이미지다.

## 사용 매체

- MoveIt 화면: `~/Videos/Screencasts/Screencast from 11-24-2026 03:24:34 PM.webm`의 5초 프레임
- MuJoCo Viewer 사진: `~/Pictures/Screenshots/Screenshot from 2026-12-08 16-23-55.png`
- 동역학 데모: 프로젝트 `_artifacts/mujoco/openarm_v2_pedestal_demo.mp4`

Screencasts 폴더에는 정지 사진 대신 WEBM 녹화가 있어 필요한 프레임을 추출했다.
원본 매체는 수정하지 않았으며, 표시 영역 자르기는 PPT의 이미지 crop으로 적용했다.

## 재생성

프로젝트 루트에서 실행한다. 매체는 이미 `assets/`에 모아 두었으므로
기존 스크린샷 폴더에 접근하지 않고도 PPTX를 다시 만들 수 있다.

```bash
.venvs/mujoco/bin/python -m pip install python-pptx
.venvs/mujoco/bin/python _docs/ppt/build_labmeeting.py

libreoffice --headless --convert-to pdf \
  --outdir _docs/ppt \
  _docs/ppt/CELOS_OpenArm_V2_MuJoCo_LabMeeting.pptx
```

## 확인한 범위

- PPTX 5장과 각 장의 발표자 노트
- XML 구조 및 모든 도형의 슬라이드 내부 배치
- MP4 내장 데이터와 원본의 바이트 일치
- LibreOffice를 통한 PDF 변환 및 5장 렌더링 육안 확인

PowerPoint 앱에서의 실제 슬라이드 쇼 재생은 이 환경에서 확인하지 않았다.
