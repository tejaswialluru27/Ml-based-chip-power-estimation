"""Run the complete ML-based chip power estimation workflow."""
from pathlib import Path
import sys
from src.data_generator import generate_dataset
from src.evaluate_models import evaluate_and_plot
from src.predict_power import predict_power

ROOT = Path(__file__).resolve().parent
DATA = ROOT/"data/chip_power_dataset.csv"
RESULTS = ROOT/"results"
MODELS = ROOT/"models"

def main():
    print("\nML-Based Chip Power Estimation")
    print("="*36)
    if not DATA.exists():
        print("Dataset missing; generating reproducible educational dataset...")
        generate_dataset(DATA)
    metrics, best = evaluate_and_plot(DATA, RESULTS, MODELS)
    print("\nTest-set model comparison:")
    print(metrics.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
    print(f"\nSelected model: {best}")
    print(f"Plots and metrics saved in: {RESULTS}")
    print("\nEnter design details to estimate dynamic power.")
    print("Use Ctrl+C to exit.")
    try:
        values = {
            "flip_flops": int(input("Number of flip-flops: ")),
            "logic_gates": int(input("Number of logic gates: ")),
            "multiplexers": int(input("Number of multiplexers: ")),
            "adders": int(input("Number of adders: ")),
            "registers": int(input("Number of registers: ")),
            "frequency_mhz": float(input("Clock frequency (MHz): ")),
            "voltage_v": float(input("Supply voltage (V): ")),
            "switching_activity": float(input("Switching activity (0 to 1): ")),
            "effective_capacitance_pf": float(input("Effective capacitance (pF): "))
        }
        result = predict_power(values, MODELS)
        print(f"\nEstimated dynamic power: {result['dynamic_power_mw']:.6f} mW")
        print(f"Model: {result['model']}")
        print("Note:", result["warning"])
        import pandas as pd
        out = RESULTS/"prediction_history.csv"
        row = pd.DataFrame([{**values, **result}])
        row.to_csv(out, mode="a", header=not out.exists(), index=False)
        print(f"Prediction appended to {out}")
    except (ValueError, FileNotFoundError) as exc:
        print(f"\nInput/prediction error: {exc}")
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nExited.")

if __name__ == "__main__":
    main()
