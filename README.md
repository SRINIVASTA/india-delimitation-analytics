# 🏛️ India Delimitation & Women's Reservation Analytics

An enterprise data science repository and interactive **8-tab Streamlit** web application modeling India's **2026 Delimitation Bills** (Constitution 132nd Amendment & Delimitation Second Bill, 2026), the **33% Women's Reservation Act** (106th Constitutional Amendment), **16th Finance Commission (2026–31) Centre–State Fiscal Transfers**, and **Legislator Compensation & Exchequer Costs** across the statutory **2011 Census** (`1,210,854,977`) and **2026 Projected Population** (`~1.43B`).

## About

**India Delimitation & Women's Reservation Analytics** provides a modular, reproducible data engineering and policy simulation pipeline to evaluate how parliamentary expansion, North–South seat parity, horizontal gender reservations, and fiscal devolution interact across India's 28 States and 8 Union Territories.

Built and maintained by [@SRINIVASTA](https://github.com) (**Tanakala AI Solutions**), this repository hosts an 8-tab Streamlit web gateway, a YAML-driven legislative transformation engine, a Loosemore–Hanby disproportionality calculator, and automated GitHub Actions CI/CD validation.

<p align="center">
  <img src="assets/desktop.png" alt="India Delimitation & Women's Reservation Analytics Dashboard" width="100%">
</p>

## Modules in this repo

| Module | Description |
| :--- | :--- |
| `src/delimitation/schema.py` | Strict schema and checksum validator enforcing 36-state completeness, 2011 population parity (`1,210,854,977`), and valid SC/ST demographic bounds. |
| `src/delimitation/transforms.py` | Core legislative engine computing 1.5x proportional expansion, vertical SC/ST quotas, horizontal 33% Women's Reservation, and uncapped population counterfactuals. |
| `src/delimitation/metrics.py` | Political science metrics module calculating the **Loosemore–Hanby Disproportionality Index** and macro-regional North–South seat ratios. |
| `src/delimitation/cli.py` | Production CLI batch pipeline exporting validated analytical tables into `.csv` and `.parquet` formats. |
| `app/streamlit_app.py` | Interactive 8-tab Streamlit web gateway featuring a live policy simulator sidebar, KPI scorecards, and an on-screen Data Governance Disclaimer. |
| `app/components/choropleth_map.py` | Self-contained geospatial visualization module mapping all 36 Indian States and Union Territories with zero external network dependencies. |
| `app/components/demographic_shift.py` | Comparative demographic engine measuring 15-year population drift (`2011 → 2026`) and federal seat protection buffers. |
| `app/components/gdp_fiscal_transfer.py` | Economic & fiscal federalism module comparing State GSDP, growth, per-citizen tax paid, and **16th Finance Commission (2026–31)** tax devolution. |
| `app/components/legislator_expenses.py` | Compensation & exchequer cost analyzer comparing uniform MP pay (`₹2.86L/mo`), state-wise MLA pay, and optional housing/travel/PSO security perks. |
| `app/components/executive_summary.py` | Dynamic methodology, cross-tab South vs. North synthesis, and 5-point data audit expander updating live with sidebar parameters. |
| `app/components/ui_chrome.py` | Enterprise UI chrome suppression, responsive metric card typography, and fixed **Tanakala AI Solutions** attribution footer. |
| `tests/test_transforms.py` | Comprehensive Pytest suite validating legislative math, 36-state schema integrity, 16th FC devolution totals, map coordinates, and MLA salary mappings. |

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph Ingestion_Validation_Layer["Data Ingestion & Governance Layer"]
        A["data/raw/census_2011_seed.csv<br>36 States/UTs: 2011/2026 Pop, GSDP & 16th FC"] e1@-->|"Load Seed CSV"| B["schema.py<br>Checksum & Schema Guard"]
        C["config/settings.yaml<br>Legislative Constants (1.5x, 33%)"] e2@-->|"Inject Policy Params"| D["transforms.py<br>Legislative Transformation Engine"]
        B e3@-->|"Validated DataFrame"| D
    end

    subgraph Analytics_Metrics_Layer["Core Analytics & Metrics Engine"]
        D e4@-->|"Expanded Seats & Quotas"| E["metrics.py<br>Loosemore-Hanby & Bloc Ratios"]
        D e5@-->|"Batch Export"| F["cli.py<br>CSV & Parquet Generator"]
    end

    subgraph Streamlit_Presentation_Layer["Interactive Web UI Layer (8 Tabs)"]
        E e6@-->|"Real-Time Simulation"| G["app/streamlit_app.py<br>Policy Simulator, KPI Cards & Disclaimer"]
        G e7@-->|"Tabs 1–3 & Tab 8"| H["North-South Ratios, Women Quota & Load"]
        G e8@-->|"Tab 4"| I["choropleth_map.py<br>India Geospatial Map"]
        G e9@-->|"Tab 5"| J["demographic_shift.py<br>2011 vs. 2026 Shift Analysis"]
        G e10@-->|"Tab 6"| K["gdp_fiscal_transfer.py<br>GSDP & 16th FC Transfers"]
        G e11@-->|"Tab 7"| L["legislator_expenses.py<br>MP/MLA Income & Exchequer Cost"]
        G e12@-->|"Footer & Chrome"| M["executive_summary.py + ui_chrome.py"]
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
    e11@{ animate: true }
    e12@{ animate: true }
```
### Key Analytical Findings & Capabilities

* **North vs. South Federal Seat Parity:** Under the 2026 Bill's ~1.5x proportional expansion (`543 → 824` state-rounded MPs; `4,123 → 6,188` MLAs), South India's 5 states retain **23.67% (`195` seats)** vs. **19.44% (`160` seats)** under an uncapped 2026 population redistribution—preserving a **35-seat federal buffer** (`3.23 : 1` Rest-of-India to South ratio).
* **Horizontal 33% Women's Reservation:** Models the **106th Constitutional Amendment** horizontally across **General**, **SC**, and **ST** categories—allocating **280 Women MPs** and **2,063 Women MLAs** while keeping open seats nearly unchanged (`~544` vs. `543` today).
* **GDP & 16th Finance Commission Fiscal Transfers:** South India generates **31.0% of GSDP** (`₹117.0L Cr` | `₹4,20,194`/citizen—**1.86x** the non-South average) and **29.6% of Central taxes** (`₹39,577`/citizen—**1.71x** the non-South average of `₹23,093`), while receiving **17.0% of the 16th FC devolved tax pool** (`₹9,302`/citizen vs. `₹10,979`/citizen for others), resulting in a net per-citizen outflow **2.50x higher** (`-₹30,275` vs. `-₹12,114`).
* **MP & MLA Income & Exchequer Scaling:** Tracks uniform Lok Sabha MP pay (`₹2.86L/mo`) against state-wise MLA pay (`₹0.90L–₹2.80L/mo`), quantifying the **~₹442 Cr/yr** direct cash payroll expansion (and **~₹774 Cr/yr** with housing, travel & baseline PSO security perks) plus **₹1,405 Cr/yr** in MPLADS funds.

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
│   │   ├── choropleth_map.py              # Tab 4: Interactive India geospatial bubble map
│   │   ├── demographic_shift.py           # Tab 5: 2011 vs. 2026 population shift analysis
│   │   ├── gdp_fiscal_transfer.py         # Tab 6: State GSDP & 16th FC fiscal transfers
│   │   ├── legislator_expenses.py         # Tab 7: MP/MLA income & exchequer cost toggle
│   │   ├── executive_summary.py           # Dynamic methodology, synthesis & 5-point audit
│   │   └── ui_chrome.py                   # Chrome suppression, metric CSS & Tanakala AI footer
│   ├── __init__.py
│   └── streamlit_app.py                   # Main 8-tab Streamlit web dashboard & disclaimer
├── config/
│   └── settings.yaml                      # Decoupled legislative constants & regional blocs
├── data/
│   ├── raw/
│   │   └── census_2011_seed.csv           # Audited 36-row State/UT demographic & fiscal dataset
│   └── processed/                         # Generated CSV & Parquet outputs
├── src/
│   └── delimitation/
│       ├── __init__.py
│       ├── schema.py                      # Data integrity & checksum guards
│       ├── transforms.py                  # Core legislative & quota calculation engine
│       ├── metrics.py                     # Disproportionality & regional summary metrics
│       └── cli.py                         # Command-line batch pipeline
├── tests/
│   └── test_transforms.py                 # Automated Pytest unit, schema, map & fiscal tests
├── pyproject.toml                         # Modern Python packaging configuration
├── requirements.txt                       # Streamlit Cloud & production dependencies
└── README.md                              # Project documentation & architecture
```

## Installation & Local Setup

```bash
# 1. Clone the repository
git clone https://github.com
cd india-delimitation-analytics

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install package and dependencies
pip install -e ".[dev]" -r requirements.txt

# 4. Run automated tests and CLI batch pipeline
pytest -v
python -m delimitation.cli

# 5. Launch the 8-tab Streamlit Web App
streamlit run app/streamlit_app.py
```

## Data Governance & Analytical Disclaimer

* **Statutory vs. Modeled Figures:** State-wise **2011 Census populations (`1,210,854,977`)**, current parliamentary/assembly seats (`543` MPs / `4,123` MLAs), and Lok Sabha MP direct cash compensation (`₹2.86 lakh/month`) reflect official statutory records.
* **Demographic & Macroeconomic Projections:** **2026 population figures** represent cohort-component projections (pending the 2027 Census of India). **State GSDP**, **nominal growth rates**, and **Central tax contribution shares** are analytical estimates synthesized from MoSPI, Union Budget, and CBDT/GST collections—note that corporate headquarters effects (e.g., Mumbai in Maharashtra and NCR in Delhi) attribute pan-India corporate tax remittances to host states.
* **Fiscal Transfer Scope:** **16th Finance Commission (2026–31)** figures model the **41% horizontal tax devolution pool (`₹15.26 Lakh Crore`)** and exclude non-devolution central grants, Centrally Sponsored Schemes (CSS), and direct central capital expenditure in states.
* **Legislator Perks & Security:** In-kind housing, travel, medical, and baseline PSO security costs (`+₹30L/yr` per MP; `+₹12L/yr` per MLA) represent standardized administrative estimates; specialized threat-based VIP security (`Y+/Z/Z+`) is excluded from baseline averages.
* **License & Intended Use:** Licensed under the MIT License — Copyright (c) 2026 [SRINIVASTA](https://github.com). Built strictly for **data science demonstration, academic research, and public policy simulation** by **Tanakala AI Solutions**. Not an official government publication.

---

* **Lead Architect & Developer:** [T A Srinivas (Srinivasta)](https://github.com) • **Tanakala AI Solutions**


### 🌐 Let’s Connect

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/srinivasta)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)

<div align="center">

<br>

💡 *“Bridging two decades of financial wisdom with modern AI to deliver real-world, data-powered solutions.”*

</div>
