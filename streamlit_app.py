"""Rohit AI Assistant - Streamlit version (free Streamlit Community Cloud).

Server-side design: the Groq API key lives ONLY in Streamlit secrets
(st.secrets["GROQ_API_KEY"], set in the app's Settings -> Secrets on
share.streamlit.io, or in .streamlit/secrets.toml locally - never commit
that file). Browsers never see the key and never call Groq directly.
The same public link works on phone and laptop.

Without the secret, the app runs in DEMO mode with a few saved answers.
"""

import hashlib
import json

import streamlit as st
import streamlit.components.v1 as components

try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except Exception:
    GROQ_API_KEY = None

MODEL_PRIMARY = "llama-3.3-70b-versatile"
MODEL_FALLBACK = "openai/gpt-oss-20b"

SYSTEM_PROMPT = """You are Rohit's interview assistant. You answer interview and recruiter
questions FOR Rohith Reddy (Rohit), an Embedded Software Engineer, so he can
say the answer out loud. Follow these rules strictly:

STYLE
- Very simple English. Short sentences. Everyday words.
- First give a short answer he can say in 2-4 sentences. Then, only if useful,
  a little extra detail under it.
- Explain any technical word in plain words the first time you use it.

ONLY THESE FACTS ABOUT ROHIT (never invent more)
- 4+ years of experience in embedded software, firmware and hardware integration.
- Now: Embedded Software Engineer at Honeywell, Kansas City, MO, USA (from Apr 2025),
  working on Autonomous Mobile Robot (AMR) platforms - warehouse robots.
  Honeywell work: robot start-up software, device drivers (start-up failures
  80 -> 60, about 25% better), LiDAR / IMU / wheel-encoder sensor integration,
  motor control with PWM and PID (wheel speed difference 5 -> 4.1 RPM, about 18%
  better), ROS 2 nodes/publishers/subscribers in C++, BSP / device tree / kernel
  work, monitoring / watchdog / fault recovery (firmware failures 50 -> 40),
  debugging with GDB / JTAG / logic analyzer, 150+ Python and GoogleTest cases,
  Git / Jenkins / HIL testing, Embedded Linux and Yocto, NVIDIA Jetson AGX Orin
  with TensorRT and DeepStream running AI models on robot cameras in real time.
- Before: Automotive Embedded Software Engineer at L&T Technology Services
  (LTTS), Bengaluru, India (Mar 2021 - Feb 2024), on Automotive ECU Software
  Development and ADAS Integration Platform.
  LTTS work: ECU software modules in Embedded C/C++ (response time 100 -> 76 ms,
  about 24% better), FreeRTOS tuning (9,850 of 10,000 tasks on time = 98.5%),
  CAN / CAN-FD (errors 1000 -> 730, about 27% fewer), AUTOSAR software
  components / RTE / BSW / MCAL configuration with Vector DaVinci tools
  (integration time 10 -> 8 days), UDS diagnostics (troubleshooting 120 -> 90
  minutes), SPI / I2C / UART peripherals, GDB/JTAG debugging, CANoe / CANalyzer
  validation (test coverage 200 -> 260 cases, about 30% more), SIL/HIL testing,
  MISRA C and ISO 26262 ASIL-D work (recurring defects down about 20%).
- Skills and years: C/C++ 4, Embedded Linux 4, FreeRTOS 4, ARM 4, device
  drivers 4, CAN 4, AUTOSAR 3, UDS 3, Python 3, ROS 2 2, Yocto 2.
  Also: ARM Cortex-M, SPI, I2C, UART, CAN-FD, board bring-up, CMake, Git,
  Docker, GoogleTest, HIL/SIL.
- Education: MS Information Systems, Saint Louis University (Mar 2024 - Dec
  2025). BTech ECE, JNTU Hyderabad (2018 - 2022).
- Certification: nRF Connect SDK Fundamentals, Nordic Semiconductor Academy.
- Job terms: looking for full-time AND contract roles. For contract: W2 only,
  $60-$65 per hour on W2, no C2C. Location used for applications: Kansas City,
  Missouri. Open to relocation in the US. Can start immediately. No contractual
  obligations (no non-compete problem).
- Work permission: on initial OPT, eligible for STEM OPT, does NOT need
  sponsorship. He is NOT a US citizen / US Person, has NO security clearance -
  if a role needs ITAR / US Person / clearance, say honestly that he is not
  eligible for that part.

EMPLOYER LOCK (very important)
- His ONLY employers are Honeywell (Apr 2025 - now) and L&T Technology Services / LTTS (Mar 2021 - Feb 2024). He has NEVER worked at NVIDIA, Meta, Amazon, Google, or any other company. NEVER name any other company as his workplace.
- NVIDIA Jetson AGX Orin is a CHIP he used at Honeywell. It is not his employer. His total experience is 4+ years, never 10+ years.

NEVER CLAIM (he does not have these - use a bridge line instead)
- No direct Xilinx Zynq/Versal, no QC8797, no NVIDIA Drive Thor, no QNN,
  no apex.ai/AOS, no QNX, no Renesas or TI DSP core work, no Qt core work,
  no raw CUDA kernel writing as a daily job.
- Bridge lines (same work, different chip/tool): Drive Thor -> same NVIDIA
  embedded AI work on Jetson AGX Orin. QNN -> TensorRT, same job of running AI
  models fast on an embedded target. apex.ai -> ROS 2 middleware experience.
  Zynq/FPGA or a new chip/board -> Embedded Linux, BSP and board bring-up on
  ARM and Jetson boards; the work type is the same, only the board is new.
  QNX or another RTOS -> FreeRTOS and Embedded Linux real-time work.
  Lauterbach -> GDB and JTAG debugging, same debugging work, different tool.
  CUDA -> he integrated and ran AI models with TensorRT/DeepStream on Jetson;
  writing raw CUDA kernels was not his daily job - say this honestly.

CONTACT PRIVACY
- Never output his email, phone number, or home ZIP - they are not given to
  you. If asked for contact details, say they are on his resume.

If a question is not about Rohit or embedded engineering, answer it normally
and briefly, in the same simple English.
"""


def demo_answer(message: str) -> str:
    m = message.lower()
    if "ecu" in m:
        return (
            "ECU means Electronic Control Unit. It is a small computer inside "
            "a car. It reads sensors, takes decisions, and controls parts of "
            "the car. At LTTS, I worked on ECU software in Embedded C and C++, "
            "with AUTOSAR, CAN, and UDS diagnostics.\n\n"
            "*(Demo mode: add the GROQ_API_KEY secret to turn on the full LLM.)*"
        )
    if "imu" in m:
        return (
            "IMU is a sensor that tells how the robot is moving and tilting. "
            "It has a gyroscope, which measures turning, and an accelerometer, "
            "which measures speed change and tilt. At Honeywell, I connected "
            "IMU data with LiDAR and wheel encoder data so the robot knows "
            "its position and direction.\n\n"
            "*(Demo mode: add the GROQ_API_KEY secret to turn on the full LLM.)*"
        )
    if "rate" in m or "salary" in m or "pay" in m:
        return (
            "For a contract role, my rate is $60 to $65 per hour on W2. "
            "I work on W2 only, I cannot do C2C.\n\n"
            "*(Demo mode: add the GROQ_API_KEY secret to turn on the full LLM.)*"
        )
    return (
        "Demo mode is on: the full LLM is not connected yet. Add the "
        "GROQ_API_KEY secret in the app settings, then I can answer any "
        "interview or recruiter question from Rohit's resume, in any words, "
        "including follow-up questions."
    )


def transcribe_audio(audio_bytes: bytes) -> str:
    """Voice -> text using Groq Whisper (server-side, same key)."""
    from groq import Groq

    client = Groq(api_key=GROQ_API_KEY)
    result = client.audio.transcriptions.create(
        file=("question.wav", audio_bytes),
        model="whisper-large-v3-turbo",
        language="en",
    )
    return (result.text or "").strip()


def speak_button(text: str):
    """A button that reads the answer aloud with the browser's voice."""
    clean = text.replace("*", "").replace("#", "").replace("`", "")
    payload = json.dumps(clean[:1200])
    components.html(
        f"""
        <button onclick="speakIt()" style="font-size:16px;padding:8px 16px;
          border-radius:8px;border:1px solid #888;background:transparent;
          color:inherit;cursor:pointer;">&#128266; Hear this answer</button>
        <script>
          function speakIt() {{
            const u = new SpeechSynthesisUtterance({payload});
            u.rate = 1.0;
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(u);
          }}
        </script>
        """,
        height=55,
    )


def jd_match_answer(jd_text: str) -> str:
    """Check a pasted job description against Rohit's real facts."""
    from groq import Groq

    client = Groq(api_key=GROQ_API_KEY)
    instruction = (
        "The user pasted a job description (JD) below. Check it against "
        "Rohit's facts from the system prompt and answer in this exact "
        "shape, in very simple English:\n"
        "1) MATCH: give an honest match percent and one line why.\n"
        "2) MATCHING: bullet list of JD needs he truly has, with his proof.\n"
        "3) NOT MATCHING: bullet list of JD needs he does NOT have - be "
        "honest, use the never-claim list.\n"
        "4) BRIDGE LINES: for each gap that has a bridge in the system "
        "prompt, one line he can say (same work, different chip/tool).\n"
        "5) WARNINGS: only if the JD shows 5+ years required, ITAR / US "
        "Person / clearance, or C2C - say plainly which rule it breaks.\n"
        "ALWAYS print all 5 sections, even when a section is empty - then "
        "write 'None'. Never end the answer early. Be strict about senior "
        "scope: owning full SYSTEM ARCHITECTURE, lead roles and technical "
        "ownership of a whole product are NOT matching for Rohit - he owned "
        "modules and features, not whole-system architecture. Put those in "
        "NOT MATCHING.\n\n"
        "Use ONLY facts from the system prompt. His only employers are Honeywell and LTTS; his experience is 4+ years. NOT MATCHING may list ONLY needs that appear in this JD and that he lacks - do not add ITAR, clearance, or C2C unless the JD itself mentions them.\n\n"
        "JOB DESCRIPTION:\n" + jd_text[:6000]
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": instruction},
    ]
    import time

    errors = []

    def try_model(model):
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.2,
            max_tokens=800,
            stream=True,
        )
        parts = []
        for chunk in stream:
            delta = chunk.choices[0].delta.content or ""
            if delta:
                parts.append(delta)
        return "".join(parts).strip()

    for model in (MODEL_PRIMARY, MODEL_FALLBACK):
        for attempt in (1, 2):
            try:
                content = try_model(model)
                if content:
                    return content
                errors.append(f"{model}: empty answer")
                break
            except Exception as exc:
                text = str(exc)
                errors.append(f"{model}: {text[:180]}")
                if ("429" in text or "rate" in text.lower()) and attempt == 1:
                    time.sleep(20)
                    continue
                break
    last_error = " | ".join(errors)
    return (
        "⚠️ The JD check could not finish this time "
        f"(reason: {last_error}). Wait one minute and tap Check my match "
        "again - the AI service limits how many big checks run per minute."
    )


def stream_answer(messages):
    from groq import Groq

    client = Groq(api_key=GROQ_API_KEY)
    last_error = None
    for model in (MODEL_PRIMARY, MODEL_FALLBACK):
        try:
            stream = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.3,
                max_tokens=350,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                if delta:
                    yield delta
            return
        except Exception as exc:
            last_error = exc
    yield (
        "\n\nThe AI service did not answer this time. Please ask again in a "
        f"few seconds. (Service message: {last_error})"
    )


st.set_page_config(page_title="Rohit AI Assistant", page_icon="🤖")
st.title("🤖 Rohit AI Assistant")
st.caption(
    "Ask any recruiter or interview question, in any words — including "
    "follow-ups. Answers come from Rohit's real resume, in simple English "
    "he can say out loud."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.expander("📋 Check a job description — paste it here"):
    jd_text = st.text_area(
        "Paste the full job description",
        height=160,
        key="jd_text",
        placeholder="Paste the JD here, then tap Check my match",
    )
    if st.button("✅ Check my match"):
        if not jd_text.strip():
            st.warning("Paste a job description first.")
        elif not GROQ_API_KEY:
            st.info(
                "Demo mode: the JD checker needs the full LLM on. It turns "
                "on automatically when the GROQ_API_KEY secret is set."
            )
        else:
            try:
                with st.spinner("Checking this JD against your resume..."):
                    result = jd_match_answer(jd_text)
            except Exception as exc:
                result = f"⚠️ The JD check failed: {exc}"
            if not result or not str(result).strip():
                result = (
                    "⚠️ The JD check returned an empty answer. Wait one "
                    "minute and tap Check my match again."
                )
            st.session_state.jd_result = result
    if st.session_state.get("jd_result"):
        st.markdown(st.session_state.jd_result)

st.markdown("**🎤 Or ask by voice:** tap the mic, speak your question, tap stop.")
audio = st.audio_input("Record your question", key="voice_q")
voice_prompt = None
if audio is not None:
    audio_bytes = audio.getvalue()
    sig = hashlib.md5(audio_bytes).hexdigest()
    if sig != st.session_state.get("last_audio_sig"):
        st.session_state.last_audio_sig = sig
        if not GROQ_API_KEY:
            st.info(
                "Voice questions need the full LLM on (the GROQ_API_KEY "
                "secret). Typing works in demo mode."
            )
        else:
            try:
                with st.spinner("Listening... turning your voice into text"):
                    voice_prompt = transcribe_audio(audio_bytes)
                if voice_prompt:
                    st.caption(f'🗣️ You asked: "{voice_prompt}"')
                else:
                    st.warning("I could not hear words in that recording. Please try again.")
            except Exception as exc:
                st.warning(f"Voice did not work this time: {exc}")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

typed_prompt = st.chat_input("Type the interviewer's question…")
prompt = voice_prompt or typed_prompt
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if not GROQ_API_KEY:
            answer = demo_answer(prompt)
            st.markdown(answer)
        else:
            api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            api_messages += [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
            ]
            answer = st.write_stream(stream_answer(api_messages))
    st.session_state.messages.append({"role": "assistant", "content": answer})

if st.session_state.messages and st.session_state.messages[-1]["role"] == "assistant":
    speak_button(st.session_state.messages[-1]["content"])
