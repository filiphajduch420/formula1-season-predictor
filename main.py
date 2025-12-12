import subprocess
import sys
import os
import time


def run_script(script_name):
    """
    Spustí Python skript a počká na jeho dokončení.
    Pokud skript selže, zastaví celý proces.
    """
    print(f"\n" + "=" * 60)
    print(f"🚀 SPOUŠTÍM: {script_name}")
    print("=" * 60)

    start_time = time.time()

    # Spuštění skriptu jako podprocesu
    # sys.executable zajistí, že se použije stejný Python (venv), ve kterém běží main.py
    try:
        result = subprocess.run([sys.executable, script_name], check=True)

        end_time = time.time()
        duration = end_time - start_time
        print(f"✅ {script_name} dokončen úspěšně ({duration:.2f} s).")

    except subprocess.CalledProcessError as e:
        print(f"\n❌ CHYBA: Skript {script_name} skončil s chybou!")
        print("🛑 Zastavuji celou pipeline.")
        sys.exit(1)  # Ukončí program s chybovým kódem
    except FileNotFoundError:
        print(f"\n❌ CHYBA: Soubor '{script_name}' nebyl nalezen!")
        print("   Ujisti se, že jsi ve správné složce.")
        sys.exit(1)


def main():
    print("🏎️ FORMULA 1 PREDICTION PIPELINE STARTUJE...")

    # 1. KROK: Příprava dat
    # Načte CSV, sjednotí týmy, vytvoří IDčka
    run_script('data_prep.py')

    # 2. KROK: Trénink a Predikce
    # Natrénuje XGBoost, nasimuluje sezónu 2025, uloží f1_2025_prediction_full.csv
    run_script('model_xgboost.py')

    # 3. KROK: Analýza výsledků
    # Vytvoří analýzy, grafy, tabulky v /graphs a /tables
    run_script('analytics.py')

    print("🏁 HOTOVO! CELÁ PIPELINE DOBĚHLA ÚSPĚŠNĚ.")


if __name__ == "__main__":
    main()