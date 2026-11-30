"""Rohit AI Assistant - Streamlit version (free Streamlit Community Cloud).

Server-side design: the Groq API key lives ONLY in Streamlit secrets
(st.secrets["GROQ_API_KEY"], set in the app's Settings -> Secrets on
share.streamlit.io, or in .streamlit/secrets.toml locally - never commit
that file). Browsers never see the key and never call Groq directly.
The same public link works on phone and laptop.

Without the secret, the app runs in DEMO mode with a few saved answers.
"""

import streamlit as st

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
                max_tokens=500,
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

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Type the interviewer's question…")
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
