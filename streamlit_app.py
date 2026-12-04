import csv
import io
import json
import math
import time
from html import escape

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="COOKIE FACTORY | 꼬마 과자 공장의 수학 연구원",
    page_icon="🍪",
    layout="wide",
)

LEVELS = [
    {
        "name": "쿠키 수량 스피드 챌린지",
        "place": "쿠키 생산 공장",
        "difficulty": "쉬움",
        "goal": "쿠키를 묶고 배열해 하나씩 세는 것보다 빠르게 세어 봐요.",
        "intro": "우리 공장에 주문이 도착했어요! 쿠키 그림을 보고 모두 몇 개인지 알아내요.",
        "questions": [
            {"type": "multiply", "a": 12, "b": 2, "seconds": 30, "layout": "scatter"},
            {"type": "multiply", "a": 13, "b": 3, "seconds": 30, "layout": "scatter"},
            {"type": "multiply", "a": 21, "b": 3, "seconds": 25, "layout": "bundles"},
            {"type": "multiply", "a": 23, "b": 4, "seconds": 25, "layout": "compare"},
        ],
    },
    {
        "name": "곱셈 원리 연구소",
        "place": "수학 원리 연구소",
        "difficulty": "보통",
        "goal": "두 자리 수를 십의 자리와 일의 자리로 나누어 계산해요.",
        "intro": "빠르게 세는 방법을 찾았군요! 이제 곱셈의 비밀을 연구해 봐요.",
        "questions": [
            {"type": "multiply", "a": 12, "b": 3, "seconds": 25},
            {"type": "multiply", "a": 21, "b": 4, "seconds": 25},
            {"type": "multiply", "a": 23, "b": 3, "seconds": 25},
            {"type": "multiply", "a": 34, "b": 2, "seconds": 25},
        ],
    },
    {
        "name": "고장 난 포장 기계 수리하기",
        "place": "포장 기계 수리실",
        "difficulty": "보통~도전",
        "goal": "계산의 빈칸을 채우고, 받아올림을 포함한 풀이를 확인해요.",
        "intro": "기계 계산이 멈췄어요! 빠진 숫자를 찾아 기계를 고쳐 주세요.",
        "questions": [
            {"type": "fill", "a": 12, "b": 3, "seconds": 25},
            {"type": "fill", "a": 23, "b": 3, "seconds": 25},
            {"type": "fill", "a": 24, "b": 3, "seconds": 30, "carry": True},
            {"type": "challenge", "a": 123, "b": 3, "seconds": 35},
        ],
    },
    {
        "name": "쿠키 포장 기계 실험실",
        "place": "쿠키 포장 실험실",
        "difficulty": "보통",
        "goal": "상자 수와 상자당 쿠키 수를 곱셈식으로 나타내요.",
        "intro": "포장 기계를 직접 조작해 봐요. 상자마다 몇 개씩 담을까요?",
        "questions": [
            {"type": "pack", "total": 12, "seconds": 30, "hint": "12개를 3개씩 묶어 봐요."},
            {"type": "pack", "total": 24, "seconds": 30, "hint": "24개를 4개씩 묶어 봐요."},
            {"type": "pack", "total": 36, "seconds": 30, "hint": "36개를 6개씩 묶어 봐요."},
            {"type": "pack", "total": 28, "seconds": 30, "hint": "28개를 4개씩 묶어 봐요."},
        ],
    },
    {
        "name": "포장 상자 조합 연구실",
        "place": "포장 상자 조합 연구실",
        "difficulty": "도전",
        "goal": "서로 다른 상자 묶음을 더해 주문 수량을 만들어요.",
        "intro": "특별 주문이에요! 여러 크기의 상자를 조합해 목표 수량을 맞춰요.",
        "questions": [
            {"type": "combine", "total": 13, "seconds": 35},
            {"type": "combine", "total": 17, "seconds": 35},
            {"type": "combine", "total": 18, "seconds": 35},
            {"type": "combine", "total": 23, "seconds": 40},
        ],
    },
    {
        "name": "공장장 특별 주문",
        "place": "공장장 특별 주문실",
        "difficulty": "도전",
        "goal": "지금까지 배운 곱셈을 새로운 주문에 적용해요.",
        "intro": "마지막 특별 주문이에요. 꼬마 연구원의 실력을 보여 주세요!",
        "questions": [
            {"type": "multiply", "a": 24, "b": 3, "seconds": 30},
            {"type": "multiply", "a": 32, "b": 2, "seconds": 30},
            {"type": "repair", "a": 24, "b": 3, "wrong": 612, "seconds": 30},
            {"type": "custom", "seconds": 40},
        ],
    },
]

BADGES = [
    "쿠키 수 세기 달인",
    "곱셈 원리 탐험가",
    "기계 수리 전문가",
    "포장 연구원",
    "상자 조합 마스터",
    "최고의 쿠키 공장장",
]

SCENE_COLORS = ["#fff1d2", "#e7f2ff", "#f4eaff", "#e8f7e9", "#fff0e2", "#ffeaf0"]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;600;700;800&display=swap');
    :root { --ink:#573d35; --brown:#a66a3f; --cream:#fff5e6; --orange:#ffd08a; }
    .stApp { background: linear-gradient(145deg,#fffaf2,#fff2e4 52%,#fff8ef); color:var(--ink); }
    .block-container { max-width:1100px; padding:1.2rem 1.2rem 3rem; }
    h1,h2,h3,.brand { color:var(--ink); font-family:'Jua','Noto Sans KR',sans-serif; }
    .brand { background:linear-gradient(120deg,#ffe8ad,#ffe2dc); border:2px solid #f5d399;
      border-radius:24px; padding:1rem 1.35rem; margin-bottom:1rem; }
    .brand h1 { margin:0; font-size:2.35rem; }
    .brand p { margin:.25rem 0 0; font-size:1.05rem; }
    .factory-sky { position:relative; overflow:hidden; min-height:104px; margin:.5rem 0 1rem;
      border-radius:22px; background:linear-gradient(180deg,#c8e9ff 0%,#eaf6ff 67%,#b5df9b 68%,#9ecf82 100%);
      border:3px solid #fff; box-shadow:0 5px 0 #e7d5c1; }
    .factory-building { position:absolute; bottom:17px; left:12%; font-size:3.4rem; animation:building-pop .6s ease-out both; }
    .factory-cloud { position:absolute; top:10px; left:-12%; font-size:2rem; opacity:.8; animation:cloud-drift 16s linear infinite; }
    .factory-cloud.second { top:35px; animation-duration:23s; animation-delay:-8s; }
    .factory-banner { position:absolute; right:5%; bottom:22px; font-family:'Jua',sans-serif;
      color:#573d35; background:#fff7e8; border:2px solid #d5a469; border-radius:12px;
      padding:.35rem .7rem; transform:rotate(2deg); }
    @keyframes cloud-drift { from { transform:translateX(0); } to { transform:translateX(125vw); } }
    @keyframes building-pop { from { transform:translateY(25px) scale(.8); opacity:0; } to { transform:translateY(0) scale(1); opacity:1; } }
    @keyframes cookie-bounce { 0%,100% { transform:translateY(0) rotate(-5deg); } 50% { transform:translateY(-8px) rotate(5deg); } }
    @keyframes conveyor-move { from { background-position:0 0; } to { background-position:40px 0; } }
    @keyframes sparkle { 0%,100% { transform:scale(.8) rotate(0); opacity:.55; } 50% { transform:scale(1.2) rotate(18deg); opacity:1; } }
    .cookie { animation:cookie-bounce 1.8s ease-in-out infinite; }
    .cookie:nth-child(3n) { animation-delay:.18s; }
    .cookie:nth-child(3n + 1) { animation-delay:.36s; }
    .conveyor { height:18px; border-radius:12px; margin:.7rem 0;
      background:repeating-linear-gradient(90deg,#c58a50 0 20px,#edbd7b 20px 40px);
      background-size:40px 100%; animation:conveyor-move 1s linear infinite; border:2px solid #a66a3f; }
    .sparkle { display:inline-block; animation:sparkle 1.2s ease-in-out infinite; }
    .factory-map { display:grid; grid-template-columns:repeat(6,1fr); gap:.45rem; margin:.6rem 0 1rem; }
    .map-stop { text-align:center; background:#fff; border:2px solid #ead8c3; border-radius:15px;
      padding:.55rem .25rem; color:#907f70; font-size:.84rem; line-height:1.35; }
    .map-stop .map-icon { display:block; font-size:1.5rem; }
    .map-stop.current { background:#fff0c9; border:3px solid #f0ad42; color:#573d35; transform:translateY(-3px); box-shadow:0 4px 0 #edd6b8; }
    .map-stop.done { background:#e4f6e5; border-color:#9bd09f; color:#476b49; }
    .game-prompt { border-radius:20px; padding:.9rem 1rem; margin:.5rem 0;
      background:linear-gradient(120deg,#fff,#fff5e6); border:2px solid #f0d7b8;
      box-shadow:0 4px 0 #f4e3d1; }
    .game-prompt strong { color:#a66a3f; }
    .speech { display:flex; gap:1rem; align-items:center; background:#fff; border:2px solid #edcfaa;
      border-radius:22px; padding:1rem 1.2rem; margin:.7rem 0 1rem; box-shadow:0 4px 0 #f4e3d1; }
    .speech .avatar { font-size:3.1rem; flex:0 0 auto; }
    .speech .words { font-size:1.08rem; line-height:1.65; }
    .scene { border-radius:22px; padding:1rem; margin:.7rem 0; border:1px solid #ffffff; }
    .card { background:#fff; border:2px solid #f1dfca; border-radius:18px; padding:1rem; margin:.5rem 0; }
    .big-math { background:#fff0c9; border-radius:18px; padding:.9rem; text-align:center;
      color:#503c2f; font-size:1.75rem; font-weight:800; margin:.5rem 0 1rem; }
    .cookie-board { display:grid; grid-template-columns:repeat(auto-fit,minmax(30px,1fr)); gap:5px;
      justify-items:center; align-items:center; background:#fff; padding:1rem; border-radius:18px;
      border:2px solid #f1dfca; max-height:330px; overflow:auto; }
    .cookie { font-size:1.35rem; line-height:1.35; filter:drop-shadow(0 2px 1px #d8b28a); }
    .cookie-bundle-board { display:flex; flex-wrap:wrap; gap:.45rem; justify-content:center;
      background:#fff; padding:1rem; border-radius:18px; border:2px solid #f1dfca; }
    .cookie-bundle-group { display:grid; grid-template-columns:repeat(5,1.7rem); gap:1px;
      background:#fff0c9; border:2px solid #e9c46b; border-radius:10px; padding:.3rem; }
    .cookie-loose { display:flex; gap:2px; align-items:center; background:#fff8e9;
      border:1px dashed #d7ad76; border-radius:10px; padding:.3rem; }
    .cookie-scatter { display:flex; flex-wrap:wrap; gap:.45rem; justify-content:center;
      background:#fff; padding:1rem; border-radius:18px; border:2px solid #f1dfca; }
    .bundle-row { display:flex; flex-wrap:wrap; gap:.45rem; justify-content:center; margin:.6rem 0; }
    .bundle { background:#fff0c9; border:2px solid #e9c46b; border-radius:12px; padding:.55rem;
      min-width:90px; text-align:center; font-weight:700; }
    .small-note { color:#705c51; font-size:.95rem; }
    .timer-shell { position:relative; height:37px; background:#eee2d5; border-radius:30px;
      margin:1rem 0 .25rem; overflow:visible; border:2px solid #fff; }
    .timer-fill { position:absolute; right:0; top:0; height:100%; border-radius:30px; transition:width .8s linear; }
    .timer-cookie { position:absolute; top:-18px; font-size:1.65rem; transition:right .8s linear;
      filter:drop-shadow(0 2px 1px #7f5237); z-index:2; }
    .timer-label { display:flex; justify-content:space-between; color:#725440; font-weight:700; }
    .level-pill { display:inline-block; padding:.3rem .8rem; border-radius:18px; background:#fff;
      border:1px solid #efd6b8; font-weight:700; margin-right:.25rem; }
    .step-card { background:#fff; border-left:6px solid #f2b356; border-radius:14px; padding:1rem;
      min-height:115px; font-size:1.15rem; line-height:1.7; }
    .machine { background:linear-gradient(135deg,#d9edff,#f1e8ff); border:3px dashed #91a9c5;
      border-radius:22px; padding:1rem; text-align:center; }
    .box-pack { display:inline-block; border:2px solid #c89150; border-radius:10px;
      background:#fff8e9; padding:.35rem; margin:.25rem; min-width:90px; }
    .box-pack .items { font-size:1.15rem; line-height:1.4; overflow-wrap:anywhere; }
    .footer-note { text-align:center; color:#816f61; font-size:.9rem; margin-top:1.5rem; }
    @media(max-width:600px) {
      .brand h1 { font-size:1.8rem; } .speech { gap:.45rem; padding:.8rem; }
      .speech .avatar { font-size:2.2rem; } .big-math { font-size:1.35rem; }
      .factory-map { grid-template-columns:repeat(3,1fr); }
      .factory-building { left:5%; font-size:2.9rem; }
      .factory-banner { right:3%; font-size:.82rem; }
      .cookie-board { grid-template-columns:repeat(auto-fit,minmax(24px,1fr)); gap:2px; padding:.5rem; }
      .cookie { font-size:1.1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def initialize_state():
    defaults = {
        "phase": "intro",
        "level_index": 0,
        "question_index": 0,
        "records": [],
        "score": 0,
        "badges": [],
        "sound_on": False,
        "music_on": False,
        "effects_volume": 45,
        "music_volume": 15,
        "last_sound_event": None,
        "learn_step": 0,
        "learn_elapsed": 0,
        "learn_ready": False,
        "learn_playing": False,
        "animation_tick": 0,
        "learn_seen_steps": [],
        "comprehension_checked": False,
        "comprehension_correct": False,
        "comprehension_bonus_awarded": False,
        "learning_celebration_shown": False,
        "learn_bonus_awarded": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_state()


def current_level():
    return LEVELS[st.session_state.level_index]


def current_question():
    return current_level()["questions"][st.session_state.question_index]


def question_title(question):
    kind = question["type"]
    if kind in ("multiply", "fill", "challenge", "repair"):
        return f"{question['a']} × {question['b']}"
    if kind in ("pack", "combine"):
        return f"쿠키 {question['total']}개 포장"
    return "나만의 쿠키 주문"


def start_question():
    st.session_state.phase = "game"
    st.session_state.started_at = time.time()
    st.session_state.deadline = time.time() + current_question()["seconds"]
    st.session_state.comprehension_checked = False
    st.session_state.comprehension_correct = False
    st.session_state.comprehension_bonus_awarded = False
    st.session_state.learn_bonus_awarded = False
    st.session_state.learn_seen_steps = []


def decompose(number):
    tens = number // 10 * 10
    ones = number % 10
    return ([tens] if tens else []) + ([ones] if ones else [])


def cookies_html(count, label="쿠키", layout="grid"):
    cookie = "<span class='cookie' aria-hidden='true'>🍪</span>"
    if layout == "bundles":
        groups = [f"<div class='cookie-bundle-group'>{cookie * 10}</div>" for _ in range(count // 10)]
        remainder = count % 10
        if remainder:
            groups.append(f"<div class='cookie-loose'>{cookie * remainder}</div>")
        contents = "".join(groups)
        class_name = "cookie-bundle-board"
    elif layout == "scatter":
        contents = "".join(
            f"<span class='cookie' style='transform:rotate({(index * 17) % 31 - 15}deg) translateY({index % 3}px)' aria-hidden='true'>🍪</span>"
            for index in range(count)
        )
        class_name = "cookie-scatter"
    else:
        contents = cookie * count
        class_name = "cookie-board"
    return (
        f"<div class='{class_name}' role='img' aria-label='{escape(str(count))}개의 {escape(label)}'>"
        + contents
        + "</div>"
    )


def bundle_html(number, multiplier):
    tens = number // 10
    ones = number % 10
    groups = []
    if tens:
        groups.append(
            f"<div class='bundle'>🔟 × {tens}묶음<br><span class='small-note'>"
            f"({tens * 10}개씩 {multiplier}번)</span></div>"
        )
    if ones:
        groups.append(
            f"<div class='bundle'>🍪 × {ones}개<br><span class='small-note'>"
            f"({ones}개씩 {multiplier}번)</span></div>"
        )
    return f"<div class='bundle-row'>{''.join(groups)}</div>"


def render_scene(question):
    kind = question["type"]
    st.markdown(
        f"<div class='big-math'>{escape(question_title(question))}</div>",
        unsafe_allow_html=True,
    )
    if st.session_state.level_index == 0:
        total = question["a"] * question["b"]
        st.markdown(
            f"<div class='card'>🍪 쿠키를 하나씩 구분해 세어 보세요. "
            f"그림에는 정확히 <b>{total}개</b>가 있어요.</div>",
            unsafe_allow_html=True,
        )
        layout = question.get("layout")
        st.markdown(
            cookies_html(
                total,
                layout="bundles" if layout == "bundles" else "scatter" if layout == "scatter" else "grid",
            ),
            unsafe_allow_html=True,
        )
        if question.get("layout") == "bundles":
            st.caption("쿠키를 10개씩 묶어 보면 더 편리해요. 묶음과 낱개를 함께 세어 보세요.")
        elif question.get("layout") == "compare":
            st.caption("규칙적인 배열을 살펴보세요. 줄과 묶음으로 보면 수를 더 쉽게 셀 수 있어요.")
        else:
            st.caption("쿠키가 흩어져 있어도, 같은 수씩 몇 번 있는지 곱셈식으로 나타내요.")
    elif kind in ("multiply", "fill", "challenge", "repair"):
        a, b = question["a"], question["b"]
        st.markdown(bundle_html(a, b), unsafe_allow_html=True)
        st.markdown(
            f"<div class='card' style='text-align:center'>"
            f"🍪 {a}개씩 들어 있는 묶음이 {b}개 있어요.</div>",
            unsafe_allow_html=True,
        )
        if kind == "challenge":
            st.info("🌟 심화 도전: 세 자리 수 곱셈은 선택 활동이에요. 풀이를 보며 도전해도 좋아요.")
        if kind == "repair":
            st.warning(f"기계 화면: {a} × {b} = {question['wrong']}개라고 해요. 맞는 계산일까요?")
    elif kind == "pack":
        st.markdown(
            f"<div class='card' style='text-align:center'>목표: 쿠키 {question['total']}개. "
            f"상자 수 × 상자마다 담을 쿠키 수를 정해 보세요.</div>",
            unsafe_allow_html=True,
        )
        st.caption(question["hint"])
    elif kind == "combine":
        st.markdown(
            "<div class='card' style='text-align:center'>사용할 수 있는 상자: "
            "<b>작은 상자 2개</b> · <b>중간 상자 4개</b> · <b>큰 상자 5개</b>"
            "<br>각 상자 종류와 낱개 쿠키를 골라 보세요.</div>",
            unsafe_allow_html=True,
        )
        st.caption("곱셈식의 합으로 목표 수량을 만들어요. 상자를 사용하지 않아도 돼요.")
    else:
        st.markdown("<div class='machine'>🧑‍🍳 나만의 주문을 설정해 보세요!</div>", unsafe_allow_html=True)


def evaluate(question, response):
    kind = question["type"]
    if kind == "multiply":
        return int(response["answer"]) == question["a"] * question["b"]
    if kind == "fill":
        a, b = question["a"], question["b"]
        return (
            int(response["ones"]) == (a % 10) * b
            and int(response["tens"]) == (a // 10) * 10 * b
            and int(response["answer"]) == a * b
        )
    if kind == "challenge":
        return int(response["answer"]) == question["a"] * question["b"]
    if kind == "repair":
        return int(response["answer"]) == question["a"] * question["b"]
    if kind == "pack":
        boxes, per_box = int(response["boxes"]), int(response["per_box"])
        return (
            int(response["estimate"]) == question["total"]
            and boxes * per_box == question["total"]
        )
    if kind == "combine":
        total = (
            int(response["singles"])
            + int(response["small"]) * 2
            + int(response["medium"]) * 4
            + int(response["large"]) * 5
        )
        return total == question["total"] and int(response["answer"]) == total
    if kind == "custom":
        return (
            int(response["answer"])
            == int(response["boxes"]) * int(response["per_box"])
        )
    return False


def record_answer(response, timed_out=False, skipped=False):
    question = current_question()
    now = time.time()
    correct = False if timed_out or skipped else evaluate(question, response)
    elapsed = round(now - st.session_state.started_at, 1)
    record = {
        "level": st.session_state.level_index + 1,
        "level_name": current_level()["name"],
        "question": st.session_state.question_index + 1,
        "prompt": question_title(question),
        "correct": correct,
        "timed_out": timed_out,
        "skipped": skipped,
        "response": response,
        "elapsed_seconds": elapsed,
        "learning_seconds": 0,
        "comprehension_correct": False,
    }
    st.session_state.records.append(record)
    st.session_state.current_record_index = len(st.session_state.records) - 1
    if correct:
        remaining = max(0, int(st.session_state.deadline - now))
        st.session_state.score += 100 + min(30, remaining)
        st.session_state.last_sound_event = "correct"
    else:
        st.session_state.last_sound_event = "timeout" if timed_out else "gentle"
    st.session_state.phase = "learn"
    st.session_state.learn_started_at = now
    st.session_state.learn_step = 0
    st.session_state.learn_elapsed = 0
    st.session_state.learn_ready = False
    st.session_state.learn_playing = False
    st.session_state.animation_tick = 0
    st.session_state.comprehension_checked = False
    st.session_state.learn_bonus_awarded = False
    st.session_state.learning_celebration_shown = False


def answer_form(question):
    kind = question["type"]
    qn = st.session_state.question_index
    response = {}
    with st.form(f"answer_form_{st.session_state.level_index}_{qn}"):
        if kind == "fill":
            st.write("계산 기계의 빈칸을 채워 주세요.")
            c1, c2 = st.columns(2)
            with c1:
                response["ones"] = st.number_input("일의 자리 계산", min_value=0, max_value=999, step=1, key=f"ones_{qn}")
            with c2:
                response["tens"] = st.number_input("십의 자리 계산", min_value=0, max_value=999, step=1, key=f"tens_{qn}")
            response["answer"] = st.number_input("두 결과를 더한 답", min_value=0, max_value=9999, step=1, key=f"fill_answer_{qn}")
        elif kind == "challenge":
            response["answer"] = st.number_input("전체 쿠키 수", min_value=0, max_value=9999, step=1, key=f"challenge_answer_{qn}")
        elif kind == "repair":
            response["answer"] = st.number_input("고친 계산의 답", min_value=0, max_value=9999, step=1, key=f"repair_answer_{qn}")
        elif kind == "pack":
            preferred_per_box = [3, 4, 6, 4][qn]
            preferred_boxes = question["total"] // preferred_per_box
            c1, c2 = st.columns(2)
            with c1:
                response["boxes"] = st.number_input("상자 수", min_value=1, max_value=36, value=preferred_boxes, step=1, key=f"pack_boxes_{qn}")
            with c2:
                response["per_box"] = st.number_input("상자마다 담을 쿠키 수", min_value=1, max_value=36, value=preferred_per_box, step=1, key=f"pack_perbox_{qn}")
            response["estimate"] = st.number_input("먼저 예상한 전체 쿠키 수", min_value=0, max_value=1000, step=1, key=f"pack_estimate_{qn}")
        elif kind == "combine":
            st.write("작은 상자에는 2개, 중간에는 4개, 큰 상자에는 5개가 들어가요.")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                response["small"] = st.number_input("작은 상자 수", min_value=0, max_value=12, step=1, key=f"small_{qn}")
            with c2:
                response["medium"] = st.number_input("중간 상자 수", min_value=0, max_value=12, step=1, key=f"medium_{qn}")
            with c3:
                response["large"] = st.number_input("큰 상자 수", min_value=0, max_value=12, step=1, key=f"large_{qn}")
            with c4:
                response["singles"] = st.number_input("낱개 쿠키", min_value=0, max_value=30, step=1, key=f"singles_{qn}")
            response["answer"] = st.number_input("내가 만든 곱셈식의 합", min_value=0, max_value=1000, step=1, key=f"combine_answer_{qn}")
        elif kind == "custom":
            c1, c2 = st.columns(2)
            with c1:
                response["boxes"] = st.number_input("상자 수", min_value=1, max_value=12, value=3, step=1, key=f"custom_boxes_{qn}")
            with c2:
                response["per_box"] = st.number_input("쿠키 수(상자마다)", min_value=1, max_value=50, value=12, step=1, key=f"custom_perbox_{qn}")
            response["answer"] = st.number_input("내 주문의 전체 쿠키 수", min_value=0, max_value=9999, step=1, key=f"custom_answer_{qn}")
        else:
            response["answer"] = st.number_input("모두 몇 개일까요?", min_value=0, max_value=99999, step=1, key=f"answer_{qn}")
        submitted = st.form_submit_button("📦 답안 제출하기", type="primary")
    if submitted:
        if time.time() >= st.session_state.deadline:
            record_answer({}, timed_out=True)
        else:
            record_answer(response)
        st.rerun()
    if kind == "challenge":
        if st.button("심화 도전은 건너뛰고 풀이 보기", key=f"skip_{qn}"):
            record_answer({}, skipped=True)
            st.rerun()


@st.fragment(run_every="1s")
def render_timer():
    if st.session_state.phase != "game":
        return
    remaining = max(0, st.session_state.deadline - time.time())
    duration = current_question()["seconds"]
    percent = remaining / duration * 100
    color = "#62b66b" if percent > 50 else "#f0c64b" if percent > 20 else "#e86d66"
    right = max(0, 100 - percent)
    st.markdown(
        f"<div class='timer-label'><span>🏁 출발</span><span>남은 시간 {math.ceil(remaining)}초</span>"
        f"<span>🍪 만땅</span></div><div class='timer-shell'>"
        f"<div class='timer-fill' style='width:{percent:.1f}%;background:{color}'></div>"
        f"<div class='timer-cookie' style='right:{right:.1f}%'>🏃🍪</div></div>",
        unsafe_allow_html=True,
    )
    if remaining <= 0:
        record_answer({}, timed_out=True)
        st.rerun()


def explanation_steps(question):
    kind = question["type"]
    if kind in ("multiply", "fill", "challenge", "repair"):
        a, b = question["a"], question["b"]
        tens, ones = a // 10 * 10, a % 10
        steps = [
            f"먼저 {a}를 십의 자리와 일의 자리로 나눠요: {a} = {tens} + {ones}.",
            f"십의 자리 묶음을 계산해요: {tens} × {b} = {tens * b}.",
            f"일의 자리 쿠키를 계산해요: {ones} × {b} = {ones * b}.",
            f"두 결과를 더해요: {tens * b} + {ones * b} = {a * b}.",
            f"세로셈으로 확인해요: {a} × {b} = {a * b}.",
        ]
        if kind == "fill" and question.get("carry"):
            steps = [
                f"일의 자리부터 계산해요: 4 × 3 = 12. 2를 쓰고 1십을 받아올려요.",
                f"십의 자리 2십을 3배 하면 6십이고, 받아올린 1십을 더해 7십이에요.",
                f"일의 자리 2와 십의 자리 7십을 합쳐 72예요.",
                f"분해해서 확인해요: 20 × 3 = 60, 4 × 3 = 12, 60 + 12 = 72.",
                "세로셈에서 받아올림한 1은 십의 자리에 더한다는 점을 기억해요.",
            ]
        if kind == "repair":
            steps = [
                f"기계의 계산 {a} × {b} = {question['wrong']}를 살펴봐요.",
                f"{a}를 {tens}와 {ones}로 나눠 계산해요.",
                f"{tens} × {b} = {tens * b}, {ones} × {b} = {ones * b}.",
                f"부분 결과를 더하면 {tens * b} + {ones * b} = {a * b}예요.",
                f"따라서 올바른 계산은 {a} × {b} = {a * b}예요.",
            ]
        return steps
    if kind == "pack":
        total = question["total"]
        pairs = [(boxes, total // boxes) for boxes in range(1, total + 1) if total % boxes == 0]
        boxes, per_box = next(((count, each) for count, each in pairs if each in (3, 4, 6)), pairs[0])
        return [
            f"목표 쿠키는 모두 {total}개예요.",
            f"{per_box}개씩 담는 상자를 {boxes}개 만들 수 있어요.",
            f"상자 수와 상자당 쿠키 수를 곱해요: {boxes} × {per_box}.",
            f"{boxes} × {per_box} = {total}이므로 목표 수량과 같아요.",
            "상자 수와 상자당 수를 바꾸어도 곱이 같으면 같은 전체 수량이에요.",
        ]
    if kind == "combine":
        total = question["total"]
        medium = 2 if total == 13 else 3 if total == 17 else 2 if total == 18 else 2
        large = 1 if total in (13, 17) else 2 if total == 18 else 3
        return [
            f"주문은 쿠키 {total}개예요. 상자 크기별 쿠키 수를 확인해요.",
            f"중간 상자에는 4개씩 {medium}상자: 4 × {medium} = {4 * medium}.",
            f"큰 상자에는 5개씩 {large}상자: 5 × {large} = {5 * large}.",
            f"곱셈식을 더해요: 4 × {medium} + 5 × {large} = {4 * medium + 5 * large}.",
            "다른 조합도 전체 합이 목표와 같다면 정답이에요.",
        ]
    if kind == "custom":
        response = st.session_state.records[-1]["response"]
        boxes = int(response.get("boxes", 3))
        per_box = int(response.get("per_box", 12))
        return [
            "먼저 상자 수와 상자마다 담을 쿠키 수를 정해요.",
            f"상자 {boxes}개에 쿠키 {per_box}개씩 담아요.",
            f"곱셈식으로 나타내면 {boxes} × {per_box}예요.",
            f"전체 쿠키 수는 {boxes * per_box}개예요.",
            "직접 만든 주문도 곱셈식으로 정확히 표현할 수 있어요.",
        ]
    return []


def render_learning_visual(question, step):
    kind = question["type"]
    if kind in ("multiply", "fill", "challenge", "repair"):
        a, b = question["a"], question["b"]
        total = a * b
        if step == 0:
            if total <= 100:
                st.markdown(cookies_html(total), unsafe_allow_html=True)
            else:
                st.markdown(bundle_html(a, b), unsafe_allow_html=True)
                st.caption(f"심화 문제는 실제 쿠키를 모두 늘어놓는 대신 자릿값 묶음으로 보여 줘요. ({a} × {b} = {total})")
        elif step == 1:
            st.markdown(bundle_html(a, b), unsafe_allow_html=True)
            st.markdown(f"<div class='big-math'>{a} = {a // 10 * 10} + {a % 10}</div>", unsafe_allow_html=True)
        elif step == 2:
            st.markdown(f"<div class='big-math'>{a // 10 * 10} × {b} = {(a // 10 * 10) * b}</div>", unsafe_allow_html=True)
        elif step == 3:
            st.markdown(f"<div class='big-math'>{a % 10} × {b} = {(a % 10) * b}</div>", unsafe_allow_html=True)
        elif step == 4:
            st.markdown(f"<div class='big-math'>{(a // 10 * 10) * b} + {(a % 10) * b} = {total}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='machine'>📐<br><b>{a}<br>× {b}<br>────<br>{total}</b></div>", unsafe_allow_html=True)
    elif kind == "pack":
        total = question["total"]
        response = st.session_state.records[-1]["response"]
        boxes = max(1, int(response.get("boxes", 3)))
        per_box = max(1, int(response.get("per_box", total // 3)))
        st.markdown(
            "<div class='bundle-row'>"
            + "".join(
                f"<div class='box-pack'><div>📦 상자 {i+1}</div><div class='items'>"
                + "🍪" * min(per_box, 12)
                + ("…" if per_box > 12 else "")
                + "</div></div>"
                for i in range(min(boxes, 8))
            )
            + "</div>",
            unsafe_allow_html=True,
        )
        st.caption(f"선택한 식: {boxes} × {per_box} = {boxes * per_box} (목표 {total})")
    elif kind == "combine":
        response = st.session_state.records[-1]["response"]
        counts = [int(response.get(name, 0)) for name in ("small", "medium", "large")]
        sizes = [2, 4, 5]
        labels = ["작은 상자", "중간 상자", "큰 상자"]
        st.markdown(
            "<div class='bundle-row'>"
            + "".join(
                f"<div class='box-pack'><div>📦 {labels[k]} {counts[k]}개</div>"
                f"<div class='items'>{'🍪' * min(sizes[k], 5)}</div></div>"
                for k in range(3)
                if counts[k]
            )
            + "</div>",
            unsafe_allow_html=True,
        )
        singles = int(response.get("singles", 0))
        if singles:
            st.markdown(
                f"<div class='box-pack'>낱개 쿠키 🍪 × {singles}</div>",
                unsafe_allow_html=True,
            )
        terms = [f"{sizes[i]} × {counts[i]}" for i in range(3) if counts[i]]
        if singles:
            terms.append(f"1 × {singles}")
        expression = " + ".join(terms)
        combined_total = sum(counts[i] * sizes[i] for i in range(3)) + singles
        st.markdown(f"<div class='big-math'>{expression or '상자를 골라 보세요'} = {combined_total}</div>", unsafe_allow_html=True)
    else:
        response = st.session_state.records[-1]["response"]
        boxes = int(response.get("boxes", 3))
        per_box = int(response.get("per_box", 12))
        st.markdown(f"<div class='big-math'>{boxes} × {per_box} = {boxes * per_box}개</div>", unsafe_allow_html=True)


@st.fragment(run_every="1s")
def learning_panel():
    if st.session_state.phase != "learn":
        return
    question = current_question()
    record = st.session_state.records[st.session_state.current_record_index]
    elapsed = int(time.time() - st.session_state.learn_started_at)
    st.session_state.learn_elapsed = max(st.session_state.learn_elapsed, elapsed)
    if st.session_state.learn_elapsed >= 20 and not st.session_state.learn_ready:
        st.session_state.learn_ready = True
        st.rerun()
    if st.session_state.learn_playing:
        st.session_state.animation_tick += 1
        if st.session_state.animation_tick >= 2:
            st.session_state.learn_step = (st.session_state.learn_step + 1) % len(explanation_steps(question))
            st.session_state.animation_tick = 0

    st.subheader("🧑‍🍳 사장님과 풀이를 살펴봐요")
    if record["timed_out"]:
        dialogue = "시간이 끝났어요! 괜찮아요. 이번에는 함께 계산 방법을 알아봐요."
    elif record["skipped"]:
        dialogue = "심화 문제도 용기 있게 살펴봤어요! 풀이를 보며 천천히 이해해 봐요."
    elif record["correct"]:
        dialogue = "대단해요! 정답이에요. 어떻게 계산했는지 확인하면 진짜 전문가랍니다!"
    else:
        dialogue = "괜찮아요! 틀린 답은 배우는 기회예요. 쿠키를 묶어 함께 찾아볼까요?"
    if record["correct"] and not st.session_state.learning_celebration_shown:
        st.balloons()
        st.session_state.learning_celebration_shown = True
        st.toast("미션 성공! 쿠키 공장에 축하 풍선이 떴어요 🎉")
    st.markdown(f"<div class='speech'><div class='avatar'>👨‍🍳</div><div class='words'><b>사장님</b><br>{dialogue}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='big-math'>{escape(question_title(question))}</div>", unsafe_allow_html=True)

    steps = explanation_steps(question)
    step = min(st.session_state.learn_step, len(steps) - 1)
    if step not in st.session_state.learn_seen_steps:
        st.session_state.learn_seen_steps.append(step)
    st.markdown(f"<div class='step-card'><b>단계 {step + 1} / {len(steps)}</b><br>{escape(steps[step])}</div>", unsafe_allow_html=True)
    render_learning_visual(question, step)
    controls = st.columns(4)
    with controls[0]:
        if st.button("◀ 이전", disabled=step == 0, key="learn_prev"):
            st.session_state.learn_step -= 1
            st.rerun()
    with controls[1]:
        if st.button("▶ 다음", disabled=step == len(steps) - 1, key="learn_next"):
            st.session_state.learn_step += 1
            st.rerun()
    with controls[2]:
        label = "⏸ 일시정지" if st.session_state.learn_playing else "▶ 자동 재생"
        if st.button(label, key="learn_play"):
            st.session_state.learn_playing = not st.session_state.learn_playing
            st.rerun()
    with controls[3]:
        if st.button("↺ 다시 보기", key="learn_restart"):
            st.session_state.learn_step = 0
            st.session_state.animation_tick = 0
            st.session_state.learn_playing = False
            st.rerun()

    st.markdown("#### 이해 확인")
    st.write("부분곱을 더하면 전체 쿠키는 몇 개일까요?")
    with st.form(f"comprehension_{st.session_state.level_index}_{st.session_state.question_index}"):
        check_answer = st.number_input("전체 쿠키 수", min_value=0, max_value=99999, step=1, key=f"check_{st.session_state.level_index}_{st.session_state.question_index}")
        checked = st.form_submit_button("이해 확인하기")
    if checked:
        expected = question["a"] * question["b"] if "a" in question else question["total"] if "total" in question else int(record["response"].get("boxes", 1)) * int(record["response"].get("per_box", 1))
        st.session_state.comprehension_checked = True
        st.session_state.comprehension_correct = int(check_answer) == expected
        record["comprehension_correct"] = st.session_state.comprehension_correct
        if st.session_state.comprehension_correct and not st.session_state.comprehension_bonus_awarded:
            st.session_state.score += 20
            st.session_state.comprehension_bonus_awarded = True
            st.success("정확해요! 부분곱을 더해 전체 수량을 확인했어요. +20점")
        else:
            st.info(f"다시 살펴봐요. 이 문제의 전체 수량은 {expected}개예요.")
        st.rerun()
    elif st.session_state.comprehension_checked:
        if st.session_state.comprehension_correct:
            st.success("이해 확인을 완료했어요.")
        else:
            st.caption("풀이를 다시 본 뒤 이해 확인을 다시 제출할 수 있어요.")

    if not st.session_state.learn_ready:
        st.info(f"풀이를 천천히 살펴봐요. 다음으로 가기까지 {20 - st.session_state.learn_elapsed}초 남았어요.")
    all_steps_seen = len(st.session_state.learn_seen_steps) == len(steps)
    can_continue = (
        st.session_state.learn_ready
        and all_steps_seen
        and st.session_state.comprehension_checked
    )
    if st.button("다음 미션으로 →" if st.session_state.question_index < 3 or st.session_state.level_index < 5 else "최종 결과 보기 🏆", type="primary", disabled=not can_continue, key="continue_learning"):
        record["learning_seconds"] = st.session_state.learn_elapsed
        if not st.session_state.learn_bonus_awarded:
            st.session_state.score += 10
            st.session_state.learn_bonus_awarded = True
        if st.session_state.question_index < 3:
            st.session_state.question_index += 1
            start_question()
        elif st.session_state.level_index < len(LEVELS) - 1:
            if BADGES[st.session_state.level_index] not in st.session_state.badges:
                st.session_state.badges.append(BADGES[st.session_state.level_index])
            st.session_state.level_index += 1
            st.session_state.question_index = 0
            st.session_state.phase = "intro"
        else:
            if BADGES[-1] not in st.session_state.badges:
                st.session_state.badges.append(BADGES[-1])
            st.session_state.phase = "result"
        st.rerun()


def audio_panel():
    with st.expander("🔊 소리 설정", expanded=False):
        st.session_state.sound_on = st.toggle("효과음 사용", value=st.session_state.sound_on, key="sound_toggle")
        st.session_state.music_on = st.toggle("배경 음악 사용", value=st.session_state.music_on, key="music_toggle")
        c1, c2 = st.columns(2)
        with c1:
            st.session_state.effects_volume = st.slider("효과음 음량", 0, 100, st.session_state.effects_volume, key="effects_volume_slider")
        with c2:
            st.session_state.music_volume = st.slider("배경 음악 음량", 0, 50, st.session_state.music_volume, key="music_volume_slider")
        if st.session_state.sound_on or st.session_state.music_on:
            event = st.session_state.last_sound_event or "none"
            components.html(
                f"""
                <div style="font:14px sans-serif;color:#654b3e;background:#fff7e9;border-radius:12px;padding:8px">
                  <button id="startAudio" style="border:0;border-radius:9px;padding:8px 12px;background:#ffd08a;font-weight:bold">
                    🎵 소리 시작 / 다시 시작
                  </button>
                  <span>브라우저 설정에 따라 첫 클릭이 필요해요.</span>
                </div>
                <script>
                const button=document.getElementById('startAudio');
                let ctx=null, musicTimer=null;
                function tone(freq,duration,volume,wave='sine') {{
                  if(!ctx) return;
                  const osc=ctx.createOscillator(), gain=ctx.createGain();
                  osc.type=wave; osc.frequency.value=freq; gain.gain.value=volume;
                  osc.connect(gain); gain.connect(ctx.destination);
                  osc.start(); gain.gain.exponentialRampToValueAtTime(0.001,ctx.currentTime+duration);
                  osc.stop(ctx.currentTime+duration);
                }}
                button.onclick=async()=>{{
                  ctx=ctx||new (window.AudioContext||window.webkitAudioContext)();
                  await ctx.resume();
                  tone(660,.12,{(st.session_state.effects_volume/100)*0.07});
                  if({str(st.session_state.music_on).lower()} && !musicTimer) {{
                    const notes=[392,494,587,494]; let i=0;
                    musicTimer=setInterval(()=>{{tone(notes[i++%notes.length],.42,{(st.session_state.music_volume/100)*0.025});}},650);
                  }}
                  const event={json.dumps(event)};
                  if(event==='correct') {{tone(660,.18,{(st.session_state.effects_volume/100)*0.10});setTimeout(()=>tone(880,.24,{(st.session_state.effects_volume/100)*0.10}),130);}}
                  else if(event==='gentle') {{tone(440,.22,{(st.session_state.effects_volume/100)*0.07});}}
                  else if(event==='timeout') {{tone(330,.22,{(st.session_state.effects_volume/100)*0.07});}}
                }};
                </script>
                """,
                height=52,
            )
        else:
            st.caption("소리는 브라우저에서 직접 만든 짧은 음으로 재생합니다. 별도 오디오 파일은 필요하지 않아요.")


def render_intro():
    level = current_level()
    st.markdown(
        f"<div class='speech'><div class='avatar'>👨‍🍳</div><div class='words'><b>사장님</b><br>{escape(level['intro'])}</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='scene' style='background:{SCENE_COLORS[st.session_state.level_index]}'>"
        f"<span class='level-pill'>LEVEL {st.session_state.level_index + 1}</span>"
        f"<span class='level-pill'>난이도: {escape(level['difficulty'])}</span>"
        f"<h2>{escape(level['name'])}</h2><p>📍 {escape(level['place'])}</p>"
        f"<p>🎯 {escape(level['goal'])}</p><p>이번 미션: <b>4문제</b> · 문제마다 제한시간</p></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='factory-sky'><span class='factory-cloud'>☁️</span>"
        "<span class='factory-cloud second'>☁️</span><span class='factory-building'>🏭</span>"
        "<span class='factory-banner'>오늘의 쿠키 주문 🍪</span></div>",
        unsafe_allow_html=True,
    )
    render_factory_map()
    if st.button("연구 시작하기 🍪", type="primary"):
        start_question()
        st.rerun()


def render_factory_map():
    stops = []
    for index, level in enumerate(LEVELS):
        state = "done" if index < st.session_state.level_index else "current" if index == st.session_state.level_index else ""
        icon = "✅" if state == "done" else "📍" if state == "current" else "🔒"
        stops.append(
            f"<div class='map-stop {state}'><span class='map-icon'>{icon}</span>"
            f"<b>LEVEL {index + 1}</b><br>{escape(level['place'])}</div>"
        )
    st.markdown(f"<div class='factory-map'>{''.join(stops)}</div>", unsafe_allow_html=True)


def render_game():
    level = current_level()
    question = current_question()
    st.markdown(f"### LEVEL {st.session_state.level_index + 1} · {level['name']}")
    st.progress((st.session_state.question_index + 1) / 4, text=f"미션 {st.session_state.question_index + 1} / 4")
    render_timer()
    render_factory_map()
    question_lines = [
        "쿠키가 몇 개일까요? 그림을 보고 수학 탐정처럼 찾아봐요!",
        "이번 주문은 조금 달라요. 묶음과 낱개를 함께 살펴봐요!",
        "차근차근 계산해도 괜찮아요. 사장님이 응원하고 있어요!",
        "마지막 도전! 지금까지 배운 비법을 써 볼까요?",
    ]
    st.markdown(
        f"<div class='speech'><div class='avatar' style='animation:cookie-bounce 1.8s infinite'>👨‍🍳</div><div class='words'><b>사장님</b><br>"
        f"{escape(question_lines[st.session_state.question_index])} "
        f"<span class='sparkle'>✨</span></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='conveyor'></div>",
        unsafe_allow_html=True,
    )
    render_scene(question)
    answer_form(question)


def render_result():
    records = st.session_state.records
    attempted = [record for record in records if not record["skipped"]]
    correct_count = sum(record["correct"] for record in attempted)
    accuracy = round(correct_count / len(attempted) * 100) if attempted else 0
    avg_time = round(sum(record["elapsed_seconds"] for record in records) / len(records), 1) if records else 0
    st.markdown(
        "<div class='speech'><div class='avatar'>👨‍🍳</div><div class='words'><b>공장장</b><br>"
        "모든 연구실을 둘러봤어요! 쿠키를 세고, 묶고, 계산한 멋진 기록을 확인해요.</div></div>",
        unsafe_allow_html=True,
    )
    st.title("🏆 꼬마 수학 연구원 결과 리포트")
    st.balloons()
    c1, c2, c3 = st.columns(3)
    c1.metric("총점", f"{st.session_state.score}점")
    c2.metric("정답률", f"{accuracy}%")
    c3.metric("평균 해결 시간", f"{avg_time}초")
    st.subheader("레벨별 기록")
    for index, level in enumerate(LEVELS):
        subset = [r for r in attempted if r["level"] == index + 1]
        rate = round(sum(r["correct"] for r in subset) / len(subset) * 100) if subset else 0
        st.write(f"LEVEL {index + 1} · {level['name']} — {rate}% ({len(subset)}문제)")
    st.subheader("🎖️ 획득한 배지")
    st.write("　".join(f"🏅 {badge}" for badge in st.session_state.badges) or "다시 도전해 배지를 모아 보세요!")
    good = [level["name"] for index, level in enumerate(LEVELS) if any(r["level"] == index + 1 and r["correct"] for r in attempted)]
    needs_practice = [level["name"] for index, level in enumerate(LEVELS) if any(r["level"] == index + 1 and not r["correct"] for r in attempted)]
    st.success("잘 이해한 내용: " + (" · ".join(good) if good else "풀이 화면에서 원리를 살펴봤어요."))
    st.info("다시 연습하면 좋은 내용: " + (" · ".join(needs_practice) if needs_practice else "모든 미션을 정확히 해결했어요!"))
    csv_buffer = io.StringIO()
    writer = csv.DictWriter(csv_buffer, fieldnames=["level", "level_name", "question", "prompt", "correct", "timed_out", "skipped", "response", "elapsed_seconds", "learning_seconds", "comprehension_correct"])
    writer.writeheader()
    writer.writerows(records)
    st.download_button("학습 기록 CSV 다운로드", csv_buffer.getvalue().encode("utf-8-sig"), "cookie_factory_learning_record.csv", "text/csv")
    if st.button("처음부터 다시 하기"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        initialize_state()
        st.rerun()


st.markdown(
    "<div class='brand'><h1>🍪 COOKIE FACTORY</h1>"
    "<p>꼬마 과자 공장의 수학 연구원 · 곱셈을 세고, 묶고, 포장해요!</p></div>",
    unsafe_allow_html=True,
)
audio_panel()

level_index = st.session_state.level_index
st.markdown(
    f"<div class='scene' style='background:{SCENE_COLORS[level_index]}'>"
    f"<span class='level-pill'>🏭 {escape(current_level()['place'])}</span>"
    f"<span class='level-pill'>점수 {st.session_state.score}</span>"
    f"<span class='level-pill'>문제 {len(st.session_state.records)} / 24</span></div>",
    unsafe_allow_html=True,
)

if st.session_state.phase == "intro":
    render_intro()
elif st.session_state.phase == "game":
    render_game()
elif st.session_state.phase == "learn":
    learning_panel()
else:
    render_result()

st.markdown("<div class='footer-note'>정답보다 중요한 건, 내가 어떻게 계산했는지 알아가는 거예요! 🍪</div>", unsafe_allow_html=True)
