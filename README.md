# Zippto Night Owl
[Report](report.md) · [CFO memo](memo.md) · Live dashboard: https://zippto-night-owl-jtdbhdhkj8wmeiwzz6z4oy.streamlit.app/

## How to run

1. Download the dataset and put its files in `data/raw/`
2. Install and run:

```bash
pip install -r requirements.txt
python pipeline.py
streamlit run app.py
```

`pipeline.py` cleans the data and writes `reports/results.md` and `data/clean.parquet`. The dashboard reads those cleaned files, so it also runs without the raw data.
