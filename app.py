import os
import time
import io
import zipfile
import urllib.request
import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Indic Growth Signal Lab", page_icon="📈", layout="wide")

# All account and funnel data in this prototype is synthetic and editable.
ACCOUNTS = pd.DataFrame([
    ["Regional NBFCs", "Financial Services", 88, 92, 86, 74, 82, 1200, 18, 7.5],
    ["Private Hospitals", "Healthcare", 81, 84, 78, 88, 75, 850, 22, 6.8],
    ["State Departments", "Government", 76, 95, 92, 58, 61, 2400, 12, 9.0],
    ["Universities", "Education", 72, 79, 81, 69, 78, 620, 25, 5.5],
    ["Insurance TPAs", "Financial Services", 84, 89, 83, 80, 86, 1500, 20, 8.2],
    ["Diagnostic Chains", "Healthcare", 69, 74, 70, 82, 73, 430, 28, 5.2],
    ["Co-operative Banks", "Financial Services", 78, 87, 91, 63, 69, 980, 16, 7.0],
    ["Legal & Compliance Firms", "Professional Services", 65, 76, 72, 77, 80, 310, 30, 4.8],
], columns=["Account segment", "Vertical", "Document volume", "Indic language fit", "Workflow pain", "Buying readiness", "Strategic fit", "Est. monthly pages", "Est. ACV (₹ lakh)", "Sales cycle (months)"])

st.title("📈 Indic Growth Signal Lab")
st.caption("A GTM decision cockpit for Sarvam Vision · Prototype built with synthetic market assumptions")
with st.sidebar:
    st.header("Scenario controls")
    budget = st.number_input("Monthly campaign budget (₹ lakh)", min_value=1.0, max_value=100.0, value=12.0, step=1.0)
    lead_to_meeting = st.slider("Lead → meeting conversion (%)", 1, 60, 18)
    meeting_to_pilot = st.slider("Meeting → pilot conversion (%)", 1, 80, 35)
    pilot_to_paid = st.slider("Pilot → paid conversion (%)", 1, 90, 40)
    cpl = st.number_input("Blended cost per lead (₹)", min_value=100, max_value=50000, value=4000, step=500)
    st.divider()
    st.caption("Scoring weights are editable. Use these to test GTM hypotheses, not as measured market facts.")
    w_lang = st.slider("Indic language relevance", 0, 100, 25)
    w_volume = st.slider("Document volume", 0, 100, 25)
    w_pain = st.slider("Workflow pain", 0, 100, 20)
    w_buy = st.slider("Buying readiness", 0, 100, 15)
    w_fit = st.slider("Strategic fit", 0, 100, 15)

weights = [w_lang, w_volume, w_pain, w_buy, w_fit]
if sum(weights) == 0:
    weights = [1, 1, 1, 1, 1]
cols = ["Indic language fit", "Document volume", "Workflow pain", "Buying readiness", "Strategic fit"]
df = ACCOUNTS.copy()
for c in cols:
    df[c + " norm"] = df[c] / 100
# Volume normalised relative to the largest segment in the sample.
df["Document volume norm"] = df["Est. monthly pages"] / df["Est. monthly pages"].max()
df["GTM priority score"] = sum(df[c + " norm"] * w for c, w in zip(cols, weights)) / sum(weights) * 100
df = df.sort_values("GTM priority score", ascending=False)

# KPI strip
leads = int(budget * 100000 / cpl)
meetings = leads * lead_to_meeting / 100
pilots = meetings * meeting_to_pilot / 100
wins = pilots * pilot_to_paid / 100
weighted_acv = (df["Est. ACV (₹ lakh)"] * df["GTM priority score"]).sum() / df["GTM priority score"].sum()
revenue = wins * weighted_acv
cac = (budget * 100000) / wins if wins else 0
k1,k2,k3,k4 = st.columns(4)
k1.metric("Estimated leads / month", f"{leads:,.0f}")
k2.metric("Modeled paid conversions", f"{wins:.1f}")
k3.metric("Modeled pipeline value", f"₹{revenue:,.1f}L")
k4.metric("Modeled CAC", f"₹{cac:,.0f}" if wins else "—")
st.caption("All funnel outputs are scenario estimates derived from the controls above; they are not Sarvam actuals or campaign results.")

left, right = st.columns([1.25, 1])
with left:
    st.subheader("1 · Where should GTM focus?")
    st.dataframe(df[["Account segment", "Vertical", "GTM priority score", "Est. monthly pages", "Est. ACV (₹ lakh)"]].style.format({"GTM priority score":"{:.1f}", "Est. ACV (₹ lakh)":"₹{:.1f}L"}), use_container_width=True, hide_index=True)
    fig = px.bar(df, x="GTM priority score", y="Account segment", color="Vertical", orientation="h", title="ICP prioritisation score")
    fig.update_layout(height=360, margin=dict(l=10,r=10,t=45,b=10), yaxis={"categoryorder":"total ascending"})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("2 · Funnel & unit economics")
    funnel = pd.DataFrame({"Stage":["Leads","Meetings","Pilots","Paid"],"Volume":[leads,meetings,pilots,wins]})
    fig2 = px.funnel(funnel, x="Volume", y="Stage", title="Scenario conversion funnel")
    fig2.update_layout(height=360, margin=dict(l=10,r=10,t=45,b=10))
    st.plotly_chart(fig2, use_container_width=True)
    st.metric("Modeled revenue / campaign spend", f"{(revenue/(budget) if budget else 0):.1f}×")
    st.caption("Revenue/spend is a directional scenario ratio using segment ACV as a proxy; it is not recognised revenue or ROI.")

st.divider()
st.subheader("3 · Campaign playbook")
vertical = st.selectbox("Choose a target vertical", sorted(df["Vertical"].unique()))
segment = df[df["Vertical"] == vertical].iloc[0]
plays = {
    "Financial Services": ("Multilingual KYC & loan-file digitisation", "Run a 2-week document-workflow assessment with regional NBFCs and co-operative banks. Lead with extraction of identity, income and statement fields; quantify manual review time saved in a pilot."),
    "Healthcare": ("Regional-language patient-record digitisation", "Target hospital groups and diagnostic chains with a records-processing workshop. Demonstrate scanned form parsing and structured extraction; keep clinical decisions out of scope."),
    "Government": ("Legacy archive searchability programme", "Lead with a controlled archive digitisation proof-of-value for one department. Emphasise Indic scripts, table preservation and searchable outputs; plan procurement and data governance early."),
    "Education": ("Multilingual academic archive digitisation", "Target universities with scanned theses, question papers and library archives. Offer a sample-batch evaluation and show how structured Markdown/HTML can feed search systems."),
    "Professional Services": ("Regional-language case-file intelligence", "Run a small workflow discovery with legal/compliance teams. Show extraction of dates, parties and reference numbers with human review for critical fields.")
}
headline, tactic = plays.get(vertical, ("Document workflow pilot", "Run a tightly scoped proof-of-value."))
st.markdown(f"**Recommended wedge:** {headline}")
st.write(tactic)
st.write(f"**First segment to test:** {segment['Account segment']} · Priority score {segment['GTM priority score']:.1f}/100 · Assumed ACV ₹{segment['Est. ACV (₹ lakh)']:.1f} lakh")

st.divider()
st.subheader("4 · Try Sarvam Vision on a document")
st.write("Upload a PDF, PNG or JPG. The app submits the document to Sarvam Document AI Parse, waits for processing, and lets you download the parsed output.")
upload = st.file_uploader("Choose a sample document", type=["pdf", "png", "jpg", "jpeg"])
lang = st.selectbox("Document language", ["indic", "en-IN", "hi-IN", "ta-IN", "te-IN", "bn-IN", "mr-IN", "gu-IN", "kn-IN", "ml-IN", "pa-IN", "ur-IN", "or-IN"])

if upload and st.button("Process with Sarvam Vision", type="primary"):
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        st.error("SARVAM_API_KEY not found. Make sure your .env file is in the project folder and contains SARVAM_API_KEY=your_key. Restart Streamlit after changing .env.")
    else:
        try:
            from sarvamai import SarvamAI
            client = SarvamAI(api_subscription_key=api_key)
            with st.spinner("Submitting document to Sarvam Vision…"):
                job = client.doc_ai.parse(
                    file=[(upload.name, upload.getvalue(), upload.type or "application/octet-stream")],
                    language=lang,
                    output_format="md",
                )
            st.success(f"Job submitted · {job.job_id} · Initial status: {job.status}")

            terminal_states = {"completed", "partially_completed", "failed", "rejected"}
            status_area = st.empty()
            progress = st.progress(0, text="Waiting for Sarvam Document AI…")
            final_status = None
            deadline = time.time() + 600  # Stop waiting after 10 minutes.

            while time.time() < deadline:
                time.sleep(5)
                final_status = client.doc_ai.get_status(job_id=job.job_id)
                state = str(final_status.status).lower()
                usage = getattr(final_status, "usage", None)
                processed = getattr(usage, "pages_processed", None) if usage else None
                total = getattr(usage, "pages_total", None) if usage else None
                page_note = f" · Pages processed: {processed}/{total}" if processed is not None and total is not None else ""
                status_area.info(f"Job status: **{state}**{page_note} · Job ID: `{job.job_id}`")
                if state in terminal_states:
                    break
                if processed is not None and total:
                    progress.progress(min(int(processed / total * 100), 99), text=f"Processing document… {processed}/{total} pages")
                else:
                    progress.progress(min(progress_value := int((600 - (deadline - time.time())) / 600 * 90), 95), text="Sarvam is processing your document…")

            if final_status is None or str(final_status.status).lower() not in terminal_states:
                progress.empty()
                st.warning(f"The job is still processing after 10 minutes. Your job ID is {job.job_id}. You can try again later; no need to upload repeatedly while this job is running.")
            else:
                state = str(final_status.status).lower()
                progress.progress(100, text=f"Processing finished: {state}")
                usage = getattr(final_status, "usage", None)
                if usage:
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Pages total", getattr(usage, "pages_total", "—"))
                    c2.metric("Pages processed", getattr(usage, "pages_processed", "—"))
                    c3.metric("Pages succeeded", getattr(usage, "pages_succeeded", "—"))

                if state in {"completed", "partially_completed"}:
                    with st.spinner("Preparing your parsed document…"):
                        download = client.doc_ai.get_download_url(job_id=job.job_id)
                        with urllib.request.urlopen(download.url, timeout=120) as response:
                            zip_bytes = response.read()
                    st.success("Document processing completed. Your output is ready.")
                    st.download_button(
                        "Download parsed output (ZIP)",
                        data=zip_bytes,
                        file_name=f"{upload.name.rsplit('.', 1)[0]}_sarvam_output.zip",
                        mime="application/zip",
                        type="primary",
                    )
                    try:
                        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
                            md_files = [name for name in archive.namelist() if name.lower().endswith(".md")]
                            if md_files:
                                parsed_text = archive.read(md_files[0]).decode("utf-8", errors="replace")
                                with st.expander("Preview extracted text (Markdown)", expanded=True):
                                    st.markdown(parsed_text[:20000])
                                    if len(parsed_text) > 20000:
                                        st.caption("Preview limited to the first 20,000 characters. Download the ZIP for the complete output.")
                    except zipfile.BadZipFile:
                        st.warning("The API returned a download, but it could not be previewed as a ZIP. Please use the download if available.")
                else:
                    st.error(f"Sarvam could not complete this document. Final status: {state}. Check the document format, page limit and API account permissions. Job ID: {job.job_id}")
        except Exception as e:
            st.error(f"Sarvam API request failed: {e}")
            st.caption("If this is an authentication or permission error, verify that the API key is active and that Document AI is enabled for your account.")

st.caption("Prototype note: Segment assumptions, ACVs, conversion rates and scores are illustrative. Replace them with validated customer interviews, public procurement data and measured pilot results before using them in an operating plan.")
