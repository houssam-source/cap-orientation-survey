#!/usr/bin/env python
# ------------------------------------------------------------
# Cap Orientation – Survey (Streamlit)
# ------------------------------------------------------------
#  • Shows intro + consent
#  • Asks “Which group are you?” -> branches to the correct block
#  • Collects every answer in a dictionary
#  • On submit writes a row to `responses.csv` (or Google Sheet)
# ------------------------------------------------------------

import streamlit as st
import pandas as pd
import datetime
import os

# ------------------------------------------------------------------
# ---------- CONFIG ------------------------------------------------
# ------------------------------------------------------------------
CSV_FILE = "responses.csv"                # local file – change if you like
GOOGLE_SHEET = None                      # e.g. "CapOrientationResponses"
# If you set GOOGLE_SHEET you must also fill the 2 lines below with the
# path to your service‑account JSON file.
GOOGLE_CREDS_JSON = "path/to/your-service-account.json"

# ------------------------------------------------------------------
# ---------- HELPERS ------------------------------------------------
# ------------------------------------------------------------------
def init_storage():
    """Create CSV with header if it does not exist."""
    if not os.path.isfile(CSV_FILE):
        # header will be built after the first submission (dynamic)
        pd.DataFrame().to_csv(CSV_FILE, index=False)

def write_to_csv(row_dict):
    """Append one response (dict) to the CSV."""
    df = pd.DataFrame([row_dict])
    # if file empty → write header
    if not os.path.isfile(CSV_FILE) or os.path.getsize(CSV_FILE) == 0:
        df.to_csv(CSV_FILE, mode="a", index=False, header=True)
    else:
        df.to_csv(CSV_FILE, mode="a", index=False, header=False)

# ------------------------------------------------------------------
# ---------- MAIN UI ------------------------------------------------
# ------------------------------------------------------------------
def main():
    st.set_page_config(page_title="Cap Orientation Survey", layout="centered")
    st.title("🧭 Cap Orientation – Academic & Career Survey")
    st.info(
        """
        We are building a free‑to‑try digital platform that helps Moroccan students pick 
        the right academic path and reduces re‑orientation. Your answers are anonymous 
        and will only be used for product research.
        """
    )

    # ----------------------------------------------------------------
    # 1️⃣ CONSENT (must be accepted before anything else)
    # ----------------------------------------------------------------
    consent = st.checkbox(
        "I agree to share my answers for research purposes.", value=False
    )
    if not consent:
        st.warning("Please check the box above to continue.")
        st.stop()

    # ----------------------------------------------------------------
    # 2️⃣ WHICH GROUP?  (branching point)
    # ----------------------------------------------------------------
    group = st.radio(
        "Which group best describes you?",
        ("Student", "Parent / Guardian", "School staff (teacher, counselor, admin)"),
    )

    # --------------------------------------------------------------
    # 3️⃣ COLLECT ANSWERS ------------------------------------------------
    # --------------------------------------------------------------
    # Use a dict that will survive across reruns
    if "answers" not in st.session_state:
        st.session_state.answers = {}

    # ---- 3A – COMMON VALUES (timestamp, group) --------------------
    st.session_state.answers["timestamp"] = datetime.datetime.utcnow().isoformat()
    st.session_state.answers["group"] = group

    # --------------------------------------------------------------
    # 4️⃣ BLOCKS
    # --------------------------------------------------------------
    if group == "Student":
        student_block()
    elif group == "Parent / Guardian":
        parent_block()
    else:
        school_block()

    # --------------------------------------------------------------
    # 5️⃣ OPTIONAL DEMO‑TEST (shown to everyone)
    # --------------------------------------------------------------
    demo_test_block()

    # --------------------------------------------------------------
    # 6️⃣ SUBMIT BUTTON
    # --------------------------------------------------------------
    if st.button("🚀 Submit my answers"):
        # Basic validation – make sure required fields are filled
        missing = [k for k, v in st.session_state.answers.items() if v in (None, "", [], ())]

        if missing:
            st.error(f"Please answer all required questions before submitting.")
            st.stop()

        # Write locally
        write_to_csv(st.session_state.answers)

        # Optional: write to Google Sheet (uncomment if you configured it)
        # write_to_google_sheet(st.session_state.answers)

        st.success("✅ Thanks! Your answers have been recorded.")
        # Clear the session so the user can start a brand‑new entry
        st.session_state.clear()
        st.experimental_rerun()


# ------------------------------------------------------------------
# ---------- BLOCK DEFINITIONS ---------------------------------------
# ------------------------------------------------------------------
def student_block():
    st.subheader("🧑‍🎓 Student Block")
    # 1️⃣ Level of study
    level = st.selectbox(
        "What is your current level of study?",
        (
            "1st year high‑school (10ᵗʰ)",
            "2nd year high‑school (11ᵗʰ)",
            "3rd year high‑school (12ᵗʰ)",
            "First‑year university",
            "2nd‑year university or later",
        ),
    )
    st.session_state.answers["student_level"] = level

    # 2️⃣ Confidence (1‑5)
    confidence = st.slider(
        "Do you feel confident that you have chosen the right academic track?",
        min_value=1,
        max_value=5,
        step=1,
    )
    st.session_state.answers["student_confidence"] = confidence

    # 3️⃣ Anxiety sources (checkboxes, max 3)
    anxiety_opts = [
        "Not knowing which fields match my interests",
        "Fear of failing",
        "Cost of tuition / living",
        "Location / family pressure",
        "Lack of information about programs",
        "Other (please specify)",
    ]
    anxiety = st.multiselect(
        "What is your biggest source of anxiety when thinking about your future studies? (Select up to 3)",
        anxiety_opts,
    )
    st.session_state.answers["student_anxiety"] = anxiety

    # 4️⃣ Used any online tool?
    used_tool = st.radio(
        "Have you ever used any online tool (career‑test, quiz, platform) to help you choose a study path?",
        ("Yes", "No"),
    )
    st.session_state.answers["student_used_tool"] = used_tool

    if used_tool == "Yes":
        tool_detail = st.text_area(
            "If yes, which one(s) and how helpful were they? (optional)",
            placeholder="Name the tool and briefly describe your experience",
        )
        st.session_state.answers["student_tool_detail"] = tool_detail

    # 5️⃣ Willingness‑to‑pay
    wtp = st.radio(
        "How much would you be willing to pay per month for a service that gives you:\n"
        "(a) a personalized list of 3‑5 study paths,\n"
        "(b) explanations why they fit you,\n"
        "(c) a single 30‑min mentoring session?",
        ("$0 (free)", "$3‑5", "$6‑9", "$10‑15", "$16+"),
    )
    st.session_state.answers["student_wtp"] = wtp

    # 6️⃣ Free mentor session?
    mentor = st.radio(
        "Would you be interested in booking a free 30‑min “career‑advisor” session now?",
        ("Yes", "No"),
    )
    st.session_state.answers["student_mentor_interest"] = mentor

    # 7️⃣ NPS
    nps = st.slider(
        "How likely are you to recommend a tool that solved your orientation problem to a friend?",
        min_value=0,
        max_value=10,
        step=1,
    )
    st.session_state.answers["student_nps"] = nps

    # 8️⃣ Feature priority (max 2)
    feature_opts = [
        "Real‑time updated program database",
        "Ability to compare costs & scholarships",
        "Re‑orientation pathway planning",
        "Mentor chat / Q&A",
        "Gamified progress badges",
        "Other (please specify)",
    ]
    features = st.multiselect(
        "What feature would make you use the platform every month? (Select up to 2)",
        feature_opts,
    )
    st.session_state.answers["student_feature_priority"] = features

    # 9️⃣ Open comment (optional)
    comment = st.text_area(
        "Any additional thoughts or concerns? (optional)", placeholder=""
    )
    st.session_state.answers["student_comment"] = comment


def parent_block():
    st.subheader("👨‍👩‍👧‍👦 Parent / Guardian Block")
    # 1️⃣ Child level
    level = st.selectbox(
        "What is the current education level of your child(ren)?",
        (
            "1st year high‑school (10ᵗʰ)",
            "2nd year high‑school (11ᵗʰ)",
            "3rd year high‑school (12ᵗʰ)",
            "First‑year university",
            "2nd‑year university or later",
        ),
    )
    st.session_state.answers["parent_child_level"] = level

    # 2️⃣ Involvement (1‑5)
    involvement = st.slider(
        "How involved are you in your child’s academic‑career decisions?",
        min_value=1,
        max_value=5,
        step=1,
    )
    st.session_state.answers["parent_involvement"] = involvement

    # 3️⃣ Biggest worry (checkbox up to 3)
    worry_opts = [
        "Choosing the wrong field",
        "Financial cost",
        "Admission competition",
        "Re‑orientation / dropout risk",
        "Lack of reliable guidance",
        "Other (please specify)",
    ]
    worries = st.multiselect(
        "What is your biggest worry about your child’s future education? (Select up to 3)",
        worry_opts,
    )
    st.session_state.answers["parent_worries"] = worries

    # 4️⃣ Pay for parent‑dashboard?
    pay_parent = st.radio(
        "Would you pay for a subscription that lets you see your child’s personalized career‑orientation report and progress?",
        ("Yes", "No"),
    )
    st.session_state.answers["parent_pay_interest"] = pay_parent

    if pay_parent == "Yes":
        price = st.radio(
            "If yes, what price would you consider fair per month?",
            ("$0 (free)", "$3‑5", "$6‑9", "$10‑15"),
        )
        st.session_state.answers["parent_price"] = price

    # 5️⃣ Dashboard value (1‑5)
    dashboard_val = st.slider(
        "How valuable would a “parent dashboard” be, where you can:\n"
        "(a) view your child’s test results,\n"
        "(b) watch recommended program videos,\n"
        "(c) book mentor sessions together?",
        min_value=1,
        max_value=5,
        step=1,
    )
    st.session_state.answers["parent_dashboard_value"] = dashboard_val

    # 6️⃣ NPS
    nps = st.slider(
        "Would you recommend such a platform to other parents?",
        min_value=0,
        max_value=10,
        step=1,
    )
    st.session_state.answers["parent_nps"] = nps

    # 7️⃣ Feature request (optional)
    feature_req = st.text_area(
        "Any features you would like to see that we didn’t mention? (optional)",
        placeholder="",
    )
    st.session_state.answers["parent_feature_req"] = feature_req


def school_block():
    st.subheader("🏫 School / University Block")
    # 1️⃣ Institution type
    inst_type = st.selectbox(
        "What type of institution are you representing?",
        (
            "Public high‑school",
            "Private high‑school",
            "Public university",
            "Private university",
            "Other (please specify)",
        ),
    )
    st.session_state.answers["school_institution_type"] = inst_type

    # 2️⃣ Existing digital tool?
    has_tool = st.radio(
        "Do you currently have a digital tool for student orientation?",
        ("Yes", "No"),
    )
    st.session_state.answers["school_has_tool"] = has_tool

    if has_tool == "Yes":
        tool_detail = st.text_area(
            "If yes, which tool and how satisfied are you? (optional)",
            placeholder="Tool name + short satisfaction note",
        )
        st.session_state.answers["school_tool_detail"] = tool_detail

    # 3️⃣ Biggest challenge (checkbox up to 3)
    challenge_opts = [
        "Lack of up‑to‑date programme data",
        "Too many students per counselor",
        "No systematic way to track outcomes",
        "Limited budget for external services",
        "Difficulty engaging parents",
        "Other (please specify)",
    ]
    challenges = st.multiselect(
        "What is the biggest challenge you face when guiding students toward the right programme? (Select up to 3)",
        challenge_opts,
    )
    st.session_state.answers["school_challenges"] = challenges

    # 4️⃣ SaaS interest?
    saas_interest = st.radio(
        "Would you consider a SaaS platform that provides a searchable, up‑to‑date Moroccan university‑programme database, generates personalized student reports, and gives you analytics on dropout risk?",
        ("Yes", "No"),
    )
    st.session_state.answers["school_saas_interest"] = saas_interest

    # 5️⃣ Preferred pricing model (optional)
    pricing_opts = [
        "Per‑student license (e.g., $2 per active student)",
        "Flat institutional subscription (e.g., $250/mo)",
        "Pay‑per‑report",
        "Free trial → paid upgrade",
    ]
    pricing = st.multiselect(
        "Which pricing model would suit you best? (optional)",
        pricing_opts,
    )
    st.session_state.answers["school_pricing_models"] = pricing

    # 6️⃣ Expected ROI (open)
    roi = st.text_area(
        "What would be an acceptable “break‑even” ROI for your school (e.g., reduced dropout, higher enrollment in desired programmes)?",
        placeholder="e.g. 5 % reduction in dropout",
    )
    st.session_state.answers["school_expected_roi"] = roi

    # 7️⃣ Pilot interest
    pilot = st.radio(
        "Would you be willing to pilot the platform for 3 months at a discounted rate?",
        ("Yes", "No"),
    )
    st.session_state.answers["school_pilot_interest"] = pilot

    # 8️⃣ Any other comment
    other = st.text_area(
        "Any other comments or concerns about adopting a new orientation system?",
        placeholder="",
    )
    st.session_state.answers["school_other_comments"] = other


def demo_test_block():
    """Optional demo test – shown to everyone, does not affect required logic."""
    st.subheader("⚡ Optional Demo‑Test")
    st.caption("Answer these quick questions – they are not required for the main survey.")

    # 1️⃣ Subject interest (grid 1‑5)
    subjects = [
        "Mathematics",
        "Physics / Chemistry",
        "Biology / Life Sciences",
        "Computer Science / IT",
        "Economics / Business",
        "Literature / Arts",
        "Engineering / Technical",
    ]
    grid = {}
    cols = ["1", "2", "3", "4", "5"]
    for sub in subjects:
        grid[sub] = st.radio(
            f"{sub}", cols, index=2, horizontal=True, key=f"demo_{sub}"
        )
    st.session_state.answers["demo_subject_interest"] = grid

    # 2️⃣ Self‑description (checkbox up to 3)
    descr_opts = [
        "Analytical",
        "Creative",
        "People‑oriented",
        "Independent",
        "Detail‑focused",
        "Practical / hands‑on",
    ]
    descr = st.multiselect(
        "Which of the following words best describe how you see yourself? (Select up to 3)",
        descr_opts,
    )
    st.session_state.answers["demo_self_descr"] = descr

    # 3️⃣ Most important factor when choosing a programme
    factor = st.selectbox(
        "What is the most important factor for you when choosing a university programme?",
        (
            "Reputation / ranking",
            "Cost / scholarships",
            "Location (city vs. home town)",
            "Job‑placement prospects",
            "Personal interest",
        ),
    )
    st.session_state.answers["demo_important_factor"] = factor


# ------------------------------------------------------------------
# ---------- OPTIONAL GOOGLE SHEET WRITER ---------------------------
# ------------------------------------------------------------------
def write_to_google_sheet(row_dict):
    """If you want to push to Google Sheets, fill the vars at the top and uncomment the call."""
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials

    scope = ["https://spreadsheets.google.com/feeds",
             "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_CREDS_JSON, scope)
    client = gspread.authorize(creds)

    try:
        sheet = client.open(GOOGLE_SHEET).sheet1
    except Exception as e:
        st.error(f"Google Sheet error: {e}")
        return

    # Convert dict → list respecting column order (first time you run it will create the header)
    if sheet.row_count == 0 or sheet.get_all_values() == []:
        sheet.append_row(list(row_dict.keys()))
    sheet.append_row(list(row_dict.values()))


# ------------------------------------------------------------------
# ---------- RUN ----------------------------------------------------
# ------------------------------------------------------------------
if __name__ == "__main__":
    init_storage()
    main()
