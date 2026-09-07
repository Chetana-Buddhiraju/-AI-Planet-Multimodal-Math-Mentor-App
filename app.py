from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv

from math_mentor.config import Settings
from math_mentor.core.pipeline import MathMentorPipeline
from math_mentor.models.schemas import InputMode


load_dotenv()
st.set_page_config(page_title="AI Planet Math Mentor", layout="wide")


@st.cache_resource
def get_pipeline() -> MathMentorPipeline:
    return MathMentorPipeline(Settings())


pipeline = get_pipeline()

if "extraction" not in st.session_state:
    st.session_state.extraction = None
if "solution" not in st.session_state:
    st.session_state.solution = None
if "extras" not in st.session_state:
    st.session_state.extras = None

st.title("Reliable Multimodal Math Mentor")
st.caption("RAG + Multi-Agent + HITL + Memory")

mode = st.selectbox("Input mode", [InputMode.text.value, InputMode.image.value, InputMode.audio.value])
mode_enum = InputMode(mode)

raw_text = ""
image_bytes = b""
audio_bytes = b""

if mode_enum == InputMode.text:
    raw_text = st.text_area("Type your math question", height=120)
elif mode_enum == InputMode.image:
    image_file = st.file_uploader("Upload JPG/PNG", type=["jpg", "jpeg", "png"])
    if image_file is not None:
        image_bytes = image_file.read()
        st.image(image_bytes, caption="Uploaded image", width=420)
else:
    audio_file = st.file_uploader("Upload WAV audio", type=["wav"])
    if audio_file is not None:
        audio_bytes = audio_file.read()

col_a, col_b = st.columns([1, 1])
with col_a:
    if st.button("1) Extract input"):
        st.session_state.solution = None
        st.session_state.extras = None
        st.session_state.extraction = pipeline.extract(mode_enum, raw_text, image_bytes, audio_bytes)

extraction = st.session_state.extraction
if extraction:
    st.subheader("Extraction Preview")
    if extraction.warnings:
        for w in extraction.warnings:
            st.warning(w)
    st.metric("Extraction confidence", f"{extraction.confidence:.2f}")
    confirmed_text = st.text_area("Edit/correct extracted text before solving", value=extraction.raw_text, height=140)

    with col_b:
        force_recheck = st.checkbox("Force HITL re-check")
        if st.button("2) Solve with agents"):
            solution, extras = pipeline.solve(extraction, confirmed_text, force_recheck=force_recheck)
            st.session_state.solution = solution
            st.session_state.extras = extras

solution = st.session_state.solution
extras = st.session_state.extras

if solution and extras:
    left, right = st.columns([1.4, 1])

    with left:
        st.subheader("Final Answer")
        st.write(solution.final_answer)
        st.subheader("Step-by-step Explanation")
        st.write(solution.explanation)
        st.metric("Overall confidence", f"{solution.confidence:.2f}")

        if solution.needs_hitl:
            st.error(f"HITL required: {solution.hitl_reason}")
        else:
            st.success("No HITL gate triggered.")

    with right:
        st.subheader("Agent Trace")
        for step in solution.trace:
            with st.expander(f"{step.agent} ({step.confidence:.2f})", expanded=False):
                st.write(f"Reason: {step.reason}")
                st.write(f"Summary: {step.output_summary}")

        st.subheader("Retrieved Context")
        if solution.retrieved_sources:
            for src in solution.retrieved_sources:
                with st.expander(f"{src.source} | score={src.score:.3f}"):
                    st.write(src.content)
        else:
            st.info("No relevant retrieval found. Citations intentionally omitted.")

    st.subheader("Parsed Problem")
    st.json(extras["parsed"].model_dump())

    st.subheader("Feedback")
    fb_col1, fb_col2 = st.columns([1, 1])
    with fb_col1:
        if st.button("👍 Correct"):
            pipeline.attach_feedback("correct")
            st.success("Feedback saved.")
    with fb_col2:
        comment = st.text_input("👎 Incorrect + comment")
        if st.button("Submit incorrect feedback"):
            pipeline.attach_feedback(f"incorrect: {comment}")
            st.success("Feedback saved with comment.")
