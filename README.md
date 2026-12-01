# 🏛️ India Delimitation & Women's Reservation Analytics


An enterprise data science repository and interactive **Streamlit** web application modeling India's **2026 Delimitation Bills** (Constitution 132nd Amendment & Delimitation Second Bill, 2026) and the **33% Women's Reservation Act** (106th Constitutional Amendment) across the statutory **2011 Census** baseline (`1,210,854,977`) and **2026 Projected Population** (`~1.43B`).

## About

**India Delimitation & Women's Reservation Analytics** provides a modular, reproducible data engineering and policy simulation pipeline to evaluate how parliamentary expansion, North–South seat parity, and horizontal gender reservations reshape India's democratic representation.

Built and maintained by [@SRINIVASTA](https://github.com/SRINIVASTA), this repository hosts a 6-tab Streamlit web dashboard, a YAML-driven legislative transformation engine, a Loosemore–Hanby disproportionality calculator, and automated GitHub Actions CI/CD validation.

## Modules in this repo

| Module | Description |
| :--- | :--- |
| `src/delimitation/schema.py` | Strict schema and checksum validator enforcing 36-state completeness, 2011 population parity (`1,210,854,977`), and valid SC/ST demographic bounds. |
| `src/delimitation/transforms.py` | Core legislative engine computing 1.5x proportional expansion, vertical SC/ST quotas, horizontal 33% Women's Reservation, and uncapped population counterfactuals. |
| `src/delimitation/metrics.py` | Political science metrics module calculating the **Loosemore–Hanby Disproportionality Index** and macro-regional North–South seat ratios. |
| `src/delimitation/cli.py` | Production CLI batch pipeline exporting validated analytical tables into `.csv` and `.parquet` formats. |
| `app/streamlit_app.py` | Interactive 6-tab Streamlit web gateway featuring a live policy simulator sidebar and KPI scorecards. |
| `app/components/choropleth_map.py` | Self-contained geospatial visualization module mapping all 36 Indian States and Union Territories with zero external network dependencies. |
| `app/components/demographic_shift.py` | Comparative demographic engine measuring 15-year population drift (`2011 → 2026`) and federal protection buffers. |
| `app/components/executive_summary.py` | Dynamic methodology and findings expander updating live with sidebar simulation parameters. |

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph Ingestion_Validation_Layer["Data Ingestion & Governance Layer"]
        A["data/raw/census_2011_seed.csv<br>36 States & UTs (2011 + 2026 Pop)"] e1@-->|"Load Seed CSV"| B["schema.py<br>Checksum & Schema Guard"]
        C["config/settings.yaml<br>Legislative Constants (1.5x, 33%)"] e2@-->|"Inject Policy Params"| D["transforms.py<br>Legislative Transformation Engine"]
        B e3@-->|"Validated DataFrame"| D
    end

    subgraph Analytics_Metrics_Layer["Core Analytics & Metrics Engine"]
        D e4@-->|"Expanded Seats & Quotas"| E["metrics.py<br>Loosemore-Hanby & Bloc Ratios"]
        D e5@-->|"Batch Export"| F["cli.py<br>CSV & Parquet Generator"]
    end

    subgraph Streamlit_Presentation_Layer["Interactive Web UI Layer (6 Tabs)"]
        E e6@-->|"Real-Time Simulation"| G["app/streamlit_app.py<br>Policy Simulator & KPI Cards"]
        G e7@-->|"Tab 1–3 & Tab 6"| H["Regional Ratios, Women Quota & Load"]
        G e8@-->|"Tab 4"| I["choropleth_map.py<br>India Geospatial Map"]
        G e9@-->|"Tab 5"| J["demographic_shift.py<br>2011 vs. 2026 Shift Analysis"]
        G e10@-->|"Footer Expander"| K["executive_summary.py<br>Dynamic Findings & Methodology"]
    end

    e1@{ animate: true }
    e2@{ animate: true }
    e3@{ animate: true }
    e4@{ animate: true }
    e5@{ animate: true }
    e6@{ animate: true }
    e7@{ animate: true }
    e8@{ animate: true }
    e9@{ animate: true }
    e10@{ animate: true }
```

### Key Capabilities

* **Interactive Legislative Policy Simulator:** Adjust seat expansion multipliers (`1.00x → 2.00x`), Women's Reservation percentages (`0% → 50%`), and regional filters in real time.
* **North vs. South Federal Ratio Tracking:** Compares South India's five states (`23.67%` seat share under the 2026 Bill vs. `19.44%` under a pure 2026 population model) against the Rest of India (`3.23 : 1` vs. `4.14 : 1`).
* **Horizontal 33% Women's Quota Modeling:** Computes one-third seat reservations horizontally across **General**, **Scheduled Caste (SC)**, and **Scheduled Tribe (ST)** categories for both Lok Sabha MPs and State MLAs.
* **2011 vs. 2026 Demographic Shift Analysis:** Quantifies how 15 years of uneven population growth widens malapportionment (`Loosemore–Hanby Index: 0.064 → 0.085`) while preserving federal seat buffers.

## Repository Structure

```text
india-delimitation-analytics/
├── .github/
│   └── workflows/
│       └── ci.yml                         # Automated Ruff linting, Pytest & CLI validation
├── .streamlit/
│   └── config.toml                        # Custom enterprise UI theme
├── app/
│   ├── components/
│   │   ├── __init__.py
│   │   ├── choropleth_map.py              # Interactive India geospatial bubble map
│   │   ├── demographic_shift.py           # 2011 vs. 2026 population shift tab
│   │   └── executive_summary.py           # Dynamic methodology & findings expander
│   ├── __init__.py
│   └── streamlit_app.py                   # Main 6-tab Streamlit web dashboard
├── config/
│   └── settings.yaml                      # Decoupled legislative constants & regional blocs
├── data/
│   ├── raw/
│   │   └── census_2011_seed.csv           # Audited 36-row State/UT demographic dataset
│   └── processed/                         # Generated CSV & Parquet outputs
├── src/
│   └── delimitation/
│       ├── __init__.py
│       ├── schema.py                      # Data integrity & checksum guards
│       ├── transforms.py                  # Core legislative & quota calculation engine
│       ├── metrics.py                     # Disproportionality & regional summary metrics
│       └── cli.py                         # Command-line batch pipeline
├── tests/
│   └── test_transforms.py                 # Automated Pytest unit & data test suite
├── pyproject.toml                         # Modern Python packaging configuration
├── requirements.txt                       # Streamlit Cloud & production dependencies
└── README.md                              # Project documentation & architecture
```

## Installation & Local Setup

You can clone and run **India Delimitation & Women's Reservation Analytics** locally across Windows, macOS, and Linux:

### 1. Clone the repository

```bash
git clone https://github.com
cd india-delimitation-analytics
```

### 2. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS / Linux
source venv/bin/activate

# Install package and dependencies
pip install -e ".[dev]" -r requirements.txt
```

### 3. Run automated tests & batch pipeline

```bash
# Run unit tests and schema checks
pytest -v

# Generate processed CSV and Parquet outputs
python -m delimitation.cli
```

### 4. Launch the Streamlit Web App

```bash
streamlit run app/streamlit_app.py
```

Open your browser and navigate to `http://localhost:8501`.

## 🌐 Cloud Deployment (Streamlit Community Cloud)

1. Push this repository to GitHub (`main` branch).
2. Navigate to [share.streamlit.io](https://streamlit.io) and connect your GitHub account.
3. Select `SRINIVASTA/india-delimitation-analytics`, set the main file path to `app/streamlit_app.py`, and click **Deploy**.

## License

This repository is licensed under the MIT License — Copyright (c) 2026 [SRINIVASTA](https://github.com/SRINIVASTA).

## Disclaimer

This project is developed for public policy research, data science modeling, and educational visualization. Statutory baselines rely on the **2011 Census of India** (`1,210,854,977`) and official cohort projections from the Technical Group on Population Projections.

## ⭐ Support & Contribution

If you clone, test, or build upon this repository, please consider giving it a **Star (⭐)** on GitHub—it helps others discover the project and supports continued open-source analytics.

* **Found a bug or have an idea?** Open an [Issue](https://github.com).
* **Want to extend the model?** Feel free to **Fork** this repository and submit a Pull Request.

---

* **Lead Architect & Developer:** [Srinivasta](https://github.com)

<div align="center">

### 🌐 Let’s Connect

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/srinivasta)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)

<br>

💡 *“Bridging two decades of financial wisdom with modern AI to deliver real-world, data-powered solutions.”*

</div>
