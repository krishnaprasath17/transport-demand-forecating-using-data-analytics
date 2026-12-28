# TransitIQ | Chennai Mobility Intelligence (Vercel edition)

A self-contained public-transport analytics and forecasting dashboard with 68 monthly metro observations, 10 historical annual ridership values, 35 MTC depots and forecasts through December 2028. Public-source data and the original user CSVs are organized with full provenance. Forecasting is precomputed and reproducible.

## Deploy free on Vercel
1. Create a new GitHub repository and put the contents of this folder at the repository root (not the outer folder).
2. Connect your GitHub account in Vercel and import the repo. Select the Hobby plan if eligible for non-commercial personal use.
3. Choose Framework Preset **Other** and root directory `.`. The checked-in `vercel.json` publishes `dist`; leave Build Command blank and Output Directory `dist`.
4. Deploy. New pushes to the selected Git branch can trigger deployments. Your public deployment does not require a paid OpenAI API key.
5. For a local web preview: `python -m http.server 8000 --directory dist`.

## AI without an API key
The dashboard has two clearly labeled modes:
- **Data Assistant**: immediate, deterministic natural-language queries on the verified project data, with actuals, forecasts, model performance and sources. This mode does not use a language model.
- **On-device AI (WebLLM)**: click **Enable local AI** when you want a generative assistant. This downloads a quantized Llama 3.2 1B model and runs inference in your browser with WebGPU. No cloud AI key or usage fee is needed. First download can be hundreds of MB; the browser caches the model when supported. A compatible Chrome/Edge browser, GPU memory and internet for first download are required. If WebGPU or the download fails, Data Assistant remains usable. The generated answer is an explanation, not an authoritative computation; exact data are displayed separately.

The model and WebLLM runtime are obtained from their official distribution locations. Neither questions nor project context are sent to an external inference API in this edition. The model is downloaded only after the visitor chooses to enable it.

## Forecasts and sources
- The underlying ML is trained on 2022 onward, with rolling validation and separate holdout; 2021 rounded values remain historical context.
- December 2026 is a nowcast, not actual. January 2027 to December 2028 is a forecast.
- 2027 and 2028 metro estimates are 12.35 and 12.89 crore trips respectively. MTC annual forecasts are planning scenarios due to the short series; interim FY 2026–27 is not a completed year.
- Data sources and limitations appear in the dashboard Data & sources tab, CSV downloads and report.
- Reproducible analytics: `python -m pip install -r requirements.txt`, then `python analysis.py` and `python documents.py`.
- No server-side credentials or API keys are included or necessary.
