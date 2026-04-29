# African Climate Trend Analysis (Week 0)

Exploratory analysis of historical climate data across five African nations — Ethiopia, Kenya, Sudan, Tanzania, and Nigeria — to support Ethiopia's preparations for hosting COP32 in Addis Ababa in 2027.

Data source: [NASA POWER database](https://power.larc.nasa.gov/) covering January 2015 – March 2026.

---

## Project Structure

```
├── .github/workflows/ci.yml   # GitHub Actions CI pipeline
├── .gitignore
├── requirements.txt
├── README.md
├── src/                       # Reusable Python modules
│   ├── data_processor.py
│   ├── outlier_detector.py
│   ├── time_series_analyzer.py
│   ├── cross_country_comparator.py
│   └── vulnerability_ranker.py
├── app/                       # Streamlit dashboard
│   ├── main.py
│   └── utils.py
├── notebooks/                 # Jupyter EDA notebooks
│   ├── ethiopia_eda.ipynb
│   ├── kenya_eda.ipynb
│   ├── sudan_eda.ipynb
│   ├── tanzania_eda.ipynb
│   ├── nigeria_eda.ipynb
│   └── compare_countries.ipynb
├── tests/                     # Unit and property-based tests
│   ├── test_data_processor.py
│   ├── test_outlier_detector.py
│   ├── test_vulnerability_ranker.py
│   └── test_utils.py
├── scripts/
└── data/                      # ← gitignored, place raw CSVs here
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/climate-challenge-week0.git
cd climate-challenge-week0
```

### 2. Create a virtual environment

```bash
# Using venv
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add data files

Download the NASA POWER CSV files and place them in the `data/` folder:

```
data/
├── ethiopia.csv
├── kenya.csv
├── sudan.csv
├── tanzania.csv
└── nigeria.csv
```

> **Note:** The `data/` folder is gitignored. Never commit CSV files.

---

## Running the Notebooks

```bash
jupyter notebook
```

Open notebooks in this order:
1. `notebooks/ethiopia_eda.ipynb` (and repeat for other countries)
2. `notebooks/compare_countries.ipynb`

---

## Running the Streamlit Dashboard

```bash
streamlit run app/main.py
```

The dashboard will open at `http://localhost:8501`.

> Make sure you have run the EDA notebooks first to generate the cleaned CSV files in `data/`.

---

## Running Tests

```bash
pytest tests/ -v --tb=short
```

---

## Git Workflow

```bash
# Create a feature branch
git checkout -b eda-ethiopia

# Stage and commit changes
git add .
git commit -m "feat: add Ethiopia EDA notebook"

# Push and open a Pull Request
git push origin eda-ethiopia
```

Follow [Conventional Commits](https://www.conventionalcommits.org/) for commit messages:
- `init:` — initial setup
- `feat:` — new feature
- `fix:` — bug fix
- `chore:` — maintenance
- `ci:` — CI/CD changes
- `docs:` — documentation

---

## Countries Covered

| Country   | Region       |
|-----------|-------------|
| Ethiopia  | East Africa  |
| Kenya     | East Africa  |
| Sudan     | North Africa |
| Tanzania  | East Africa  |
| Nigeria   | West Africa  |

---

## Key Climate Variables

| Variable     | Unit    | Description                        |
|--------------|---------|------------------------------------|
| T2M          | °C      | Mean daily temperature at 2m       |
| T2M_MAX      | °C      | Maximum daily temperature at 2m    |
| T2M_MIN      | °C      | Minimum daily temperature at 2m    |
| T2M_RANGE    | °C      | Daily temperature range            |
| PRECTOTCORR  | mm/day  | Bias-corrected total precipitation |
| RH2M         | %       | Relative humidity at 2m            |
| WS2M         | m/s     | Mean wind speed at 2m              |
| WS2M_MAX     | m/s     | Maximum wind speed at 2m           |
| PS           | kPa     | Surface pressure                   |
| QV2M         | g/kg    | Specific humidity at 2m            |
