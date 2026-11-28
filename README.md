# Indic Growth Signal Lab

A vibe-coded GTM strategy cockpit for **Sarvam Vision / Sarvam Document AI**. It turns product capabilities into a practical go-to-market hypothesis: which verticals to prioritise, which use cases to lead with, and what funnel economics could look like under editable assumptions.

> **Important:** This is an independent portfolio prototype, not an official Sarvam product or an analysis commissioned by Sarvam. All account scores, segment sizes, ACVs, conversion rates and funnel outputs are synthetic assumptions for scenario planning. Do not present them as Sarvam's actual performance or market research.

## What it does

1. **ICP prioritisation:** scores illustrative segments using Indic-language relevance, document volume, workflow pain, buying readiness and strategic fit.
2. **GTM funnel simulator:** models leads → meetings → pilots → paid conversions, pipeline proxy, CAC and revenue/spend sensitivity from editable inputs.
3. **Vertical playbook:** proposes a first use-case wedge and a pilot motion for financial services, healthcare, government, education and professional services.
4. **Sarvam Vision demo:** submits an uploaded document to Sarvam Document AI Parse using the `sarvamai` SDK (requires an API key).

## Product grounding

Sarvam Vision is documented as a 3B-parameter vision-language model powering Document AI. The documented workflows include Parse (full-document OCR with layout/reading order and tables), Extract (schema-based fields), Split and Classify. Sarvam documents support for 23 languages: 22 Indian languages plus English. This project focuses on the GTM opportunity around multilingual document workflows.

Useful references:
- https://docs.sarvam.ai/api/api-guides-tutorials/models/sarvam-vision
- https://docs.sarvam.ai/api/api-guides-tutorials/document-intelligence/overview
- https://docs.sarvam.ai/api/api-guides-tutorials/document-intelligence/how-to/parse
- https://docs.sarvam.ai/api/api-guides-tutorials/document-intelligence/how-to/extract

## Run locally

```bash
# 1. Clone the repository
 git clone https://github.com/YOUR-USERNAME/indic-growth-signal-lab.git
 cd indic-growth-signal-lab

# 2. Create and activate a virtual environment
 python -m venv .venv
 # Windows PowerShell:
 .venv\Scripts\Activate.ps1
 # macOS/Linux:
 source .venv/bin/activate

# 3. Install dependencies
 pip install -r requirements.txt

# 4. Start the app
 streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Enable the live Vision API demo

1. Create an API key in your Sarvam account.
2. Copy `.env.example` to `.env`.
3. Put your key in `SARVAM_API_KEY`.
4. Restart Streamlit and upload a permitted sample document.

The current demo submits a Parse job and displays the job ID/status. Job polling and result download can be added against the SDK version enabled for your account. Never commit `.env` or expose an API key in screenshots or GitHub.

## Suggested next iteration

- Add a benchmark worksheet comparing manual processing vs API-assisted processing on a consented sample set.
- Replace synthetic segment assumptions with validated interviews, pilot observations and public tender data.
- Add Extract workflows for a chosen use case (e.g., invoice fields or KYC form fields) with human review.
- Add a cohort view to compare lead source, pilot activation and paid conversion after real experiments.

## Metrics in the dashboard

The dashboard computes outputs dynamically from the assumptions and sliders. They are **modeled scenario outputs**, not measured results. The default scenario is intended to demonstrate the model, not to make claims about actual conversion, CAC, ROI or revenue.
