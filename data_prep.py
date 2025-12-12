import pandas as pd
import numpy as np
import glob
import os

# --- NASTAVENÍ ---
DATA_PATH = 'data/'

# --- MAPOVÁNÍ TÝMŮ (Sjednocení historie 2019-2025) ---
TEAM_MAPPING = {
    # 1. RACING BULLS (Toro Rosso -> AlphaTauri -> RB)
    'Scuderia Toro Rosso': 'Racing Bulls',
    'Scuderia Toro Rosso Honda': 'Racing Bulls',  # Nové
    'Toro Rosso': 'Racing Bulls',
    'AlphaTauri': 'Racing Bulls',
    'AlphaTauri Honda': 'Racing Bulls',  # Nové
    'AlphaTauri Honda RBPT': 'Racing Bulls',  # Nové
    'AlphaTauri RBPT': 'Racing Bulls',  # Nové
    'Scuderia AlphaTauri': 'Racing Bulls',
    'Scuderia AlphaTauri Honda': 'Racing Bulls',
    'Scuderia AlphaTauri RBPT': 'Racing Bulls',
    'RB': 'Racing Bulls',
    'RB Honda RBPT': 'Racing Bulls',  # Nové
    'Visa Cash App RB F1 Team': 'Racing Bulls',
    'Racing Bulls Honda RBPT': 'Racing Bulls',
    'Racing bulls Honda RBPT': 'Racing Bulls',
    'Racing Honda RBPT': 'Racing Bulls',

    # 2. ASTON MARTIN (Racing Point -> Aston Martin)
    'Racing Point': 'Aston Martin',
    'Racing Point BWT Mercedes': 'Aston Martin',  # Nové
    'BWT Racing Point F1 Team': 'Aston Martin',
    'SportPesa Racing Point F1 Team': 'Aston Martin',
    'Aston Martin': 'Aston Martin',
    'Aston Martin Mercedes': 'Aston Martin',  # Nové
    'Aston Martib Aramco Mercedes': 'Aston Martin',  # Nové (překlep v datech)
    'Aston Martin Aramco Cognizant Formula One Team': 'Aston Martin',
    'Aston Martin Aramco Mercedes': 'Aston Martin',

    # 3. ALPINE (Renault -> Alpine)
    'Renault': 'Alpine',
    'Renault F1 Team': 'Alpine',
    'Alpine': 'Alpine',
    'Alpine F1 Team': 'Alpine',
    'Alpine Renault': 'Alpine',

    # 4. SAUBER (Alfa Romeo -> Kick Sauber)
    'Alfa Romeo': 'Kick Sauber',
    'Alfa Romeo Racing': 'Kick Sauber',
    'Alfa Romeo Racing Ferrari': 'Kick Sauber',  # Nové
    'Alfa Romeo Racing ORLEN': 'Kick Sauber',
    'Alfa Romeo F1 Team Stake': 'Kick Sauber',
    'Alfa Romeo Ferrari': 'Kick Sauber',
    'Kick Sauber': 'Kick Sauber',
    'Stake F1 Team Kick Sauber': 'Kick Sauber',
    'Kick Sauber Ferrari': 'Kick Sauber',

    # 5. RED BULL
    'Red Bull Racing': 'Red Bull Racing',
    'Aston Martin Red Bull Racing': 'Red Bull Racing',
    'Red Bull Racing Honda': 'Red Bull Racing',
    'Red Bull Racing RBPT': 'Red Bull Racing',  # Nové
    'Red Bull Racing Honda RBPT': 'Red Bull Racing',
    'Red Bull Racing honda RBPT': 'Red Bull Racing',

    # 6. McLAREN
    'McLaren': 'McLaren',
    'McLaren Renault': 'McLaren',
    'McLaren Mercedes': 'McLaren',
    'McLaren F1 Team': 'McLaren',

    # 7. MERCEDES
    'Mercedes': 'Mercedes',
    'Mercedes-AMG Petronas F1 Team': 'Mercedes',

    # 8. FERRARI
    'Ferrari': 'Ferrari',
    'Scuderia Ferrari': 'Ferrari',
    'Scuderia Ferrari Mission Winnow': 'Ferrari',

    # 9. WILLIAMS
    'Williams': 'Williams',
    'Williams Racing': 'Williams',
    'ROKiT Williams Racing': 'Williams',
    'Williams Mercedes': 'Williams',

    # 10. HAAS
    'Haas F1 Team': 'Haas',
    'Haas': 'Haas',
    'Rich Energy Haas F1 Team': 'Haas',
    'Uralkali Haas F1 Team': 'Haas',
    'MoneyGram Haas F1 Team': 'Haas',
    'Haas Ferrari': 'Haas'
}


def find_file(year, file_type_pattern):
    """Inteligentní hledání souborů (ignoruje case a řeší konflikty Sprint/Quali)."""
    if not os.path.exists(DATA_PATH):
        print(f"❌ Chyba: Složka '{DATA_PATH}' neexistuje.")
        return None

    all_files = os.listdir(DATA_PATH)
    target_part = file_type_pattern.lower()
    year_str = str(year)
    candidates = []

    for f in all_files:
        f_lower = f.lower()
        if year_str not in f_lower: continue
        if target_part not in f_lower: continue

        # Konflikt: Qualifying vs Sprint Qualifying
        if "qualifying" in target_part and "sprint" not in target_part and "sprint" in f_lower:
            continue
        # Konflikt: Sprint Results vs Qualifying
        if "sprintresults" in target_part and "qualifying" in f_lower:
            continue

        candidates.append(f)

    if not candidates: return None
    return os.path.join(DATA_PATH, candidates[0])


all_data = []
print("🚀 Začínám komplexní přípravu dat (sjednocování týmů)...")

for year in range(2019, 2026):
    print(f"--- Sezóna {year} ---")

    # 1. RACE
    f = find_file(year, "raceResults")
    if f:
        df = pd.read_csv(f)
        df.columns = [c.strip() for c in df.columns]
        df = df.rename(columns={'Grid': 'Starting Grid', 'Pos': 'Position'})
        if 'Starting Grid' not in df.columns: df['Starting Grid'] = np.nan

        cols = [c for c in ['Track', 'Position', 'Driver', 'Team', 'Starting Grid'] if c in df.columns]
        df = df[cols]
        df['Session_Type'] = 'Race'
        df['Year'] = year
        all_data.append(df)

    # 2. QUALI
    f = find_file(year, "qualifyingResults")
    if f:
        df = pd.read_csv(f)
        df.columns = [c.strip() for c in df.columns]
        df['Starting Grid'] = -1
        df = df.rename(columns={'Position': 'Position'})
        if 'Team' in df.columns:
            cols = [c for c in ['Track', 'Position', 'Driver', 'Team', 'Starting Grid'] if c in df.columns]
            temp_df = df[cols].copy()
            temp_df['Session_Type'] = 'Quali'
            temp_df['Year'] = year
            all_data.append(temp_df)

    # 3. SPRINT
    f = find_file(year, "sprintResults")
    if f:
        df = pd.read_csv(f)
        df.columns = [c.strip() for c in df.columns]
        df = df.rename(columns={'Grid': 'Starting Grid'})
        if 'Team' in df.columns:
            if 'Starting Grid' not in df.columns: df['Starting Grid'] = np.nan
            cols = [c for c in ['Track', 'Position', 'Driver', 'Team', 'Starting Grid'] if c in df.columns]
            temp_df = df[cols].copy()
            temp_df['Session_Type'] = 'Sprint'
            temp_df['Year'] = year
            all_data.append(temp_df)

    # 4. SPRINT QUALI
    f = find_file(year, "sprintQualifyingResults")
    if f:
        df = pd.read_csv(f)
        df.columns = [c.strip() for c in df.columns]
        df['Starting Grid'] = -1
        if 'Team' in df.columns:
            cols = [c for c in ['Track', 'Position', 'Driver', 'Team', 'Starting Grid'] if c in df.columns]
            temp_df = df[cols].copy()
            temp_df['Session_Type'] = 'Sprint Quali'
            temp_df['Year'] = year
            all_data.append(temp_df)

if not all_data:
    print("❌ Žádná data nebyla nalezena!")
    exit()

# SPOJENÍ
final_df = pd.concat(all_data, ignore_index=True)

# --- KLÍČOVÁ ČÁST: ČIŠTĚNÍ DAT ---

print("\n🧹 Sjednocuji názvy týmů...")
# Trim whitespace
final_df['Team'] = final_df['Team'].astype(str).str.strip()

# Mapování
final_df['Team'] = final_df['Team'].map(lambda x: TEAM_MAPPING.get(x, x))

# Oprava číselných hodnot
final_df['Position'] = pd.to_numeric(final_df['Position'], errors='coerce').fillna(20)
final_df['Starting Grid'] = pd.to_numeric(final_df['Starting Grid'], errors='coerce').fillna(20)

# Vytvoření IDček
print("🔄 Generuji ID...")
for col in ['Track', 'Driver', 'Team', 'Session_Type']:
    final_df[f'{col}_ID'] = final_df[col].astype('category').cat.codes

# Uložení
output_file = 'f1_complete_data_2019_2025.csv'
final_df.to_csv(output_file, index=False)

print(f"\n✅ HOTOVO! Data jsou čistá.")
print(f"Unikátní týmy v datech: {sorted(final_df['Team'].unique())}")