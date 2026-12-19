# Machine Learning-Based Chip Power Estimation Using RTL Design Features

An educational Python/ML project that estimates **dynamic power** from simplified digital-design features. It trains and compares Linear Regression, Decision Tree, and Random Forest models, evaluates them on a held-out test set, saves the best model, and provides an interactive prediction prompt.

> **Scope and honesty:** The included dataset is generated analytically using a documented educational approximation of the dynamic-power equation. It is not measured silicon data and is not output from a calibrated EDA flow. Model scores measure how well ML reproduces this dataset's analytical targets—not real-chip accuracy. This project is not a replacement for professional EDA power analysis or signoff.

## Problem and objectives

Power estimation is important in digital VLSI design because power affects thermal limits, battery life, reliability, and system cost. This project demonstrates an early-stage workflow using RTL/design-related counts and operating assumptions to estimate dynamic power.

- Generate/load a reproducible CSV dataset.
- Validate and preprocess design features.
- Train and compare three regression algorithms.
- Report MAE, MSE, RMSE, and R² on a held-out test set.
- Save trained estimators and plots.
- Predict dynamic power for a user-entered design.

## Power fundamentals

- **Dynamic power** is consumed when circuit nodes switch and charge/discharge effective capacitances.
- **Leakage/static power** is consumed by transistor leakage even when logic is not switching.
- **Total power** is commonly treated as dynamic plus leakage (with additional short-circuit/internal components depending on the model).

The core dynamic-power relationship is:

`P_dynamic = α × C × V² × f`

where α is switching activity (dimensionless), C is effective switched capacitance (farads), V is supply voltage (volts), and f is frequency (hertz). The result is watts. This dataset stores C in pF and f in MHz, so:

`P_dynamic(mW) = α × C(pF) × V² × f(MHz) × 0.001`

The equation is an approximation; real power depends on cell/library characteristics, glitching, clock-tree activity, interconnect parasitics, workload, and operating conditions.

Leakage is deliberately excluded: a credible leakage target requires technology/process, cell-level leakage, temperature, voltage, and library data. No educational leakage approximation is presented as signoff quality.

## Dataset and features

`data/chip_power_dataset.csv` has 2,500 rows and is generated with fixed seed 42 by `src/data_generator.py`. The target is analytically generated dynamic power in mW.

| Feature | Meaning |
|---|---|
| `flip_flops` | Sequential storage elements; contributes clock and data switching loads |
| `logic_gates` | Approximate combinational logic complexity |
| `multiplexers` | Data-selection structures and associated load |
| `adders` | Arithmetic structures that contribute switching capacitance |
| `registers` | Additional storage/register count proxy |
| `frequency_mhz` | Clock frequency; higher activity rate generally increases dynamic power |
| `voltage_v` | Supply voltage; dynamic power scales approximately with V² |
| `switching_activity` | Average switching probability/activity factor α, from 0 to 1 |
| `effective_capacitance_pf` | Simplified effective switched capacitance in pF |

The effective capacitance is an educational proxy derived partly from design counts plus a seeded variation. It is not extracted parasitic capacitance. There is no external download requirement.

## Machine-learning methodology

1. Load and validate the CSV.
2. Split into training and test subsets (80/20, fixed random state).
3. Train Linear Regression, Decision Tree Regressor, and Random Forest Regressor.
4. Compare held-out test performance and select the lowest-RMSE model.
5. Save estimators in `models/` and plots/metrics in `results/`.

Metrics:
- **MAE:** average absolute prediction error; same unit as target (mW).
- **MSE:** average squared error; penalizes larger errors more strongly (mW²).
- **RMSE:** square root of MSE; same unit as target (mW).
- **R²:** variance-explained score; 1 is ideal, 0 is equivalent to predicting the test mean, and negative can be worse than that baseline.

## Visualizations

Generated under `results/`: feature distributions, correlation heatmap, actual-vs-predicted scatter, prediction-error distribution, model RMSE comparison, Random Forest feature importance, and power-vs-frequency/voltage sweeps.

## Project structure

```text
ml-based-chip-power-estimation/
├── data/
│   ├── chip_power_dataset.csv
│   └── README.md
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   ├── preprocessing.py
│   ├── train_models.py
│   ├── evaluate_models.py
│   └── predict_power.py
├── results/
│   └── README.md
├── models/
│   └── README.md
├── notebooks/
│   └── chip_power_estimation.ipynb
├── main.py
├── requirements.txt
├── run_project.bat
└── run_project.sh
```

## Installation and execution

Python 3.9+ recommended. From the project root:

**Windows PowerShell**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

**Windows:** double-click `run_project.bat` (it installs dependencies and runs the workflow).

**Linux/macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
chmod +x run_project.sh
./run_project.sh
```

The program trains/evaluates models, saves artifacts and plots, then prompts for design inputs. Example inputs (illustrative only): 500 flip-flops, 3000 logic gates, 150 multiplexers, 40 adders, 400 registers, 200 MHz, 0.9 V, activity 0.15, and 0.20 pF effective capacitance.

For the notebook:
```bash
jupyter notebook notebooks/chip_power_estimation.ipynb
```
The notebook includes the dataset exploration, model training, metrics, plots, and a sample prediction.

## Prediction interface

The terminal prompt requests the nine design features. Counts must be non-negative whole numbers; frequency, voltage, and capacitance must be positive; switching activity must be in [0, 1]. The selected model returns dynamic power in mW and appends the input/result to `results/prediction_history.csv`.

Predictions are educational estimates tied to this generated dataset and its assumptions.
## Verification Results

The project was executed successfully using Python 3.14.2.

Three regression models were trained and evaluated on the held-out test dataset.

| Model | MAE (mW) | RMSE (mW) | R² |
|---|---:|---:|---:|
| Random Forest | 0.004896 | 0.008462 | 0.962757 |
| Decision Tree | 0.008757 | 0.013765 | 0.901464 |
| Linear Regression | 0.014174 | 0.020048 | 0.790983 |

**Selected model:** Random Forest

**Interactive prediction test:**
- Flip-flops: 100
- Logic gates: 500
- Multiplexers: 50
- Adders: 25
- Registers: 50
- Clock frequency: 100 MHz
- Supply voltage: 1.2 V
- Switching activity: 0.5
- Effective capacitance: 10 pF

**Estimated dynamic power:** 0.014161 mW

The prediction was successfully generated and appended to `results/prediction_history.csv`.

These results demonstrate successful execution on the generated educational dataset, not validation against measured chip power.
## Limitations and future improvements

- Not calibrated against measured silicon or trusted EDA power reports.
- Effective capacitance is approximate; no extracted parasitics or cell library.
- No leakage/static power target.
- Does not model glitches, internal cell power, clock-tree synthesis, IR drop, process corners, or workload-specific activity traces.
- Future work: train on openly reproducible RTL-to-synthesis/STA/power flows, use Liberty and SPEF data, add process/temperature-aware leakage, and validate against trusted EDA reports.

## Reproducibility

Dataset generation and model split use fixed seed 42. Run `python src/data_generator.py` to regenerate the dataset.
