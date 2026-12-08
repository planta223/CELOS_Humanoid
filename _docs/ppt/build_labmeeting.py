"""Build the five-slide, media-embedded OpenArm V2 lab meeting deck.

Run with .venvs/mujoco/bin/python _docs/ppt/build_labmeeting.py.
Requires python-pptx and the assets collected by extract_media.py.
"""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "CELOS_OpenArm_V2_MuJoCo_LabMeeting.pptx"
W, H = 13.333333, 7.5
FONT = "Noto Sans CJK KR"
INK = "1B2430"
MUTED = "697582"
BLUE = "245CC4"
PALE = "EDF3FC"
LINE = "DDE4EC"
GRAY = "F5F7FA"
WHITE = "FFFFFF"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
prs.core_properties.title = "OpenArm V2 | MuJoCo 임포트 및 동역학 데모"
prs.core_properties.subject = "CELOS Humanoid 랩미팅 — 2026-12-08"
prs.core_properties.author = "CELOS Humanoid"
prs.core_properties.keywords = "OpenArm V2, MuJoCo, MoveIt 2, lab meeting"


def color(value):
    return RGBColor.from_string(value)


def rect(slide, x, y, w, h, fill=WHITE, stroke=None, radius=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    if stroke:
        shape.line.color.rgb = color(stroke)
        shape.line.width = Pt(0.7)
    else:
        shape.line.fill.background()
    if radius:
        shape.adjustments[0] = 0.1
    return shape


def text(slide, value, x, y, w, h, size=22, fill=INK, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(value.split("\n")):
        paragraph = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        paragraph.alignment = align
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(5)
        paragraph.line_spacing = 1.1
        run = paragraph.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color(fill)
        props = run._r.get_or_add_rPr()
        props.set("lang", "ko-KR")
        ea = OxmlElement("a:ea")
        ea.set("typeface", FONT)
        props.append(ea)
    return box


def image(slide, name, x, y, w, h, region=None):
    path = ASSETS / name
    if region is not None:
        picture = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        left, top, right, bottom = region
        picture.crop_left, picture.crop_top = left, top
        picture.crop_right, picture.crop_bottom = 1 - right, 1 - bottom
        return picture
    with Image.open(path) as source:
        iw, ih = source.size
    factor = min(w / iw, h / ih)
    pw, ph = iw * factor, ih * factor
    return slide.shapes.add_picture(
        str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
        Inches(pw), Inches(ph),
    )


def rule(slide, x1, y1, x2, y2, fill=LINE, width=1):
    shape = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    shape.line.color.rgb = color(fill)
    shape.line.width = Pt(width)
    return shape


def base(number, title, section):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(WHITE)
    text(slide, "CELOS HUMANOID  /  LAB MEETING", .58, .25, 6.3, .3, 10, MUTED)
    text(slide, section, 10.0, .25, 2.75, .3, 10, BLUE, align=PP_ALIGN.RIGHT)
    text(slide, title, .58, .85, 12.15, .65, 29, bold=True)
    rect(slide, .58, 1.65, .52, .045, BLUE)
    rule(slide, .58, 7.03, 12.75, 7.03)
    text(slide, "OpenArm V2 · MuJoCo", .58, 7.15, 6, .2, 9, MUTED)
    text(slide, "2026.12.08", 10.12, 7.15, 1.6, .2, 9, MUTED, align=PP_ALIGN.RIGHT)
    text(slide, f"{number:02d} / 05", 11.9, 7.15, .85, .2, 9, MUTED, align=PP_ALIGN.RIGHT)
    return slide


def notes(slide, content):
    slide.notes_slide.notes_text_frame.text = content


# 1 — Progress from last meeting to this meeting.
s = base(1, "MoveIt 계획 환경에서 물리 시뮬레이션으로", "PROGRESS")
text(s, "지난 보고", .65, 2.0, 3.2, .35, 13, MUTED, True)
steps = [("01", "개발환경 구축"), ("02", "OpenArm V2 확인"), ("03", "MoveIt 가상 실행")]
for y, (num, label) in zip((2.65, 3.55, 4.45), steps):
    text(s, num, .65, y, .5, .4, 14, MUTED)
    text(s, label, 1.25, y - .05, 4.6, .5, 22, MUTED)
rect(s, .58, 5.35, 5.05, .93, PALE, radius=True)
text(s, "이번", .82, 5.59, .65, .35, 13, BLUE, True)
text(s, "MuJoCo 임포트 완료", 1.6, 5.54, 3.8, .5, 22, BLUE, True)
image(s, "demo_home.png", 6.15, 2.0, 6.55, 4.7)
notes(s, "지난 발표에서는 Ubuntu 22.04 / ROS 2 Humble 개발환경 구축, OpenArm V2의 RViz 표시, MoveIt 2 fake hardware 데모까지 보고했다. 이번 작업에서는 공식 OpenArm V2 MJCF를 저장소에 추가하고, 별도 Python 환경에서 MuJoCo 로딩과 물리 계산, 녹화까지 확인했다. 오른쪽 이미지는 이번에 제작한 동역학 데모의 첫 프레임이다. 현재 MoveIt과 MuJoCo는 각각 실행되며, 서로 궤적을 주고받는 브리지는 아직 구현하지 않았다.")


# 2 — Actual screenshots make the purpose of the new environment concrete.
s = base(2, "계획한 움직임의 물리적 거동 확인", "PURPOSE")
text(s, "MoveIt 2 + fake hardware", .65, 2.0, 5.5, .5, 23, bold=True)
text(s, "MuJoCo", 7.12, 2.0, 5.0, .5, 23, BLUE, True)
image(s, "screencast_152434_5s.png", .65, 2.65, 5.5, 3.65,
      region=(.337, .102, .987, .964))
image(s, "demo_motion.png", 7.12, 2.65, 5.5, 3.65)
text(s, "경로 계획 · 가상 관절 실행", .65, 6.42, 5.6, .4, 18, MUTED)
text(s, "중력 · 관성 · actuator · 접촉", 7.12, 6.42, 5.6, .4, 18, BLUE)
notes(s, "왼쪽은 /home/kyubeom/Videos/Screencasts/Screencast from 11-24-2026 03:24:34 PM.webm의 5초 지점에서 추출한 실제 MoveIt 화면이다. 로봇이 보이는 viewport 부분만 PPT 내부에서 잘라 배치했다. 오른쪽은 이번 MuJoCo 데모의 6초 프레임이다. MoveIt fake hardware는 계획과 가상 실행을 확인하는 데 사용했다. MuJoCo는 모델의 질량과 관성, 중력, actuator 및 접촉을 포함한 운동을 계산한다. 현재 데모는 물체 조작이나 접촉 성능의 검증 실험은 아니다. 다음에는 MoveIt 궤적을 MuJoCo actuator에 전달해 추종 오차와 관절 부하를 비교한다.")


# 3 — Import evidence and concise model numbers.
s = base(3, "공식 OpenArm V2 MJCF 임포트 완료", "IMPORT")
image(s, "mujoco_viewer.png", .6, 2.03, 8.25, 4.56)
text(s, "3", 9.35, 2.05, 2.9, .8, 46, BLUE, True)
text(s, "scene 로딩 확인", 9.35, 2.90, 3.3, .4, 18)
rule(s, 9.35, 3.54, 12.65, 3.54)
text(s, "18 / 16", 9.35, 3.80, 3.35, .7, 35, BLUE, True)
text(s, "관절 / actuator", 9.35, 4.58, 3.3, .4, 18)
text(s, "MuJoCo 3.8.1\nOpenArm MJCF 3.1.0", 9.35, 5.46, 3.4, .8, 15, MUTED)
text(s, "Position  /  Effort  /  Bimanual", .65, 6.64, 7.4, .28, 12, MUTED)
notes(s, "사용자 사진 출처: /home/kyubeom/Pictures/Screenshots/Screenshot from 2026-12-08 16-23-55.png. 공식 upstream: https://github.com/enactic/openarm_mujoco, 태그 3.1.0, 실제 커밋 94570a66bd0363a8d9b58ef3f861f9447ee58678. MuJoCo 3.8.1에서 pedestal-position, pedestal-effort, bimanual 세 scene을 로드·컴파일했다. 18개 관절은 양팔 14축과 finger 4축이고, actuator는 팔 14개와 gripper drive 2개다. 각 gripper의 나머지 finger는 follower다. 이 숫자는 동작 자유도 분석 결과가 아니라 컴파일된 모델의 njnt와 nu다. 각 scene은 10 step smoke test에서 NaN/Inf 없이 실행됐다. 프로젝트 구조는 core/upstream/openarm_mujoco, core/src/celos_mujoco, .venvs/mujoco다. 공식 MJCF는 수정하지 않았다.")


# 4 — MP4 is embedded, with the real first frame as a poster.
s = base(4, "중력 하에서 양팔 위치 제어 데모", "DYNAMICS DEMO")
movie = s.shapes.add_movie(
    str(ASSETS / "openarm_v2_pedestal_demo.mp4"),
    Inches(.65), Inches(1.92), Inches(6.6), Inches(4.95),
    poster_frame_image=str(ASSETS / "demo_home.png"), mime_type="video/mp4",
)
movie.name = "OpenArm V2 dynamics demo — click to play"
text(s, "Home", 8.05, 2.18, 4.2, .6, 29, BLUE, True)
text(s, "↓", 8.15, 2.93, .8, .5, 23, MUTED)
text(s, "양팔 · 그리퍼 운동", 8.05, 3.57, 4.55, .6, 26, bold=True)
text(s, "↓", 8.15, 4.30, .8, .5, 23, MUTED)
text(s, "Home 복귀", 8.05, 4.95, 4.5, .6, 29, BLUE, True)
text(s, "Position control\ng = 9.81 m/s²   ·   Δt = 1 ms", 8.05, 5.95, 4.55, .7, 15, MUTED)
text(s, "10 s  ·  30 fps  ·  클릭하여 재생", .78, 6.64, 5.5, .24, 11, WHITE)
notes(s, "이 슬라이드는 원본 MP4를 PPTX 내부에 내장했다. PowerPoint 슬라이드 쇼에서 영상 영역을 클릭해 재생한다. 640×480, H.264 MP4, 30 fps, 300프레임, 10초다. 재생 호환성에 대비한 원본 파일은 assets/openarm_v2_pedestal_demo.mp4에 있다. 공식 pedestal-position 모델의 home keyframe에서 시작한다. 직접 작성한 부드러운 관절 위치 목표를 입력하며, qpos를 프레임마다 강제로 바꾸지 않고 mj_step으로 적분한다. 공식 질량·관성·관절 제한·position actuator kp/kv/force limit을 사용한다. gravity=(0,0,-9.81), timestep=0.001, integrator=implicitfast, solver=Newton이다. 궤적은 관절 제한 내 목표이고, MoveIt에서 생성한 경로가 아니다. Home 복귀는 목표값의 복귀이며 정량적 추종 오차는 아직 평가하지 않았다. actuator force 및 충돌 통계도 아직 계측하지 않았다.")


# 5 — Explicitly separate the evidence from future validation.
s = base(5, "임포트 완료, 다음은 모델 정합성 검증", "NEXT STEP")
text(s, "완료", .72, 2.16, 4, .5, 22, BLUE, True)
text(s, "다음 단계", 7.17, 2.16, 4.6, .5, 22, bold=True)
rule(s, 6.53, 2.18, 6.53, 5.4)
for y, left, right in [
    (3.0, "공식 모델 로딩", "URDF–MJCF FK 비교"),
    (3.81, "관절 · actuator 매핑", "TCP · 관절 축 확인"),
    (4.62, "단기 stepping · 녹화", "MoveIt 궤적 재생"),
]:
    text(s, "✓", .73, y, .5, .5, 23, BLUE, True)
    text(s, left, 1.28, y, 4.85, .55, 22)
    text(s, "→", 7.17, y, .5, .5, 22, MUTED)
    text(s, right, 7.75, y, 4.95, .55, 22)
rect(s, .65, 5.88, 12.0, .8, PALE, radius=True)
text(s, "같은 관절각 → 같은 손끝 위치?", .94, 6.05, 9.1, .44, 23, BLUE, True)
text(s, "13 tests passed", 10.18, 6.15, 2.15, .28, 11, MUTED, align=PP_ALIGN.RIGHT)
notes(s, "현재 13개 자동 테스트는 공식 세 모델 로딩, 짧은 stepping의 유한성, 관절·actuator·site 이름 존재 및 중복 검사, 제어 목표가 actuator ctrlrange 안에 드는지 등을 검증한다. 아직 URDF와 MJCF의 FK 및 좌표계가 정량적으로 같다는 뜻은 아니다. 다음 우선순위는 동일한 관절각을 두 모델에 넣고, 동일한 기준 좌표계와 TCP 정의에서 위치 및 자세 오차를 비교하는 것이다. 이를 통과하면 core/src/celos_mujoco_bridge를 구현해 MoveIt JointTrajectory 재생 및 추종 오차·actuator force 기록으로 진행한다. MuJoCo Warp는 현재 Intel 내장 GPU 환경에서 우선순위가 낮으며, NVIDIA GPU 확보와 대규모 병렬 rollout 수요가 생기면 검토한다. 10 step은 1 ms timestep 기준 10 ms의 smoke test이며 장시간 안정성 검증이 아니다.")

prs.save(OUT)
print(OUT)
