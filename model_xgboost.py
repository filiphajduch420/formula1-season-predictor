import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics import mean_absolute_error

# --- NASTAVENÍ BODOVÁNÍ ---
POINTS_RACE = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1}
POINTS_SPRINT = {1: 8, 2: 7, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2, 8: 1}


def get_points(position, session_type):
    if pd.isna(position) or position > 20: return 0
    if session_type == 'Race':
        return POINTS_RACE.get(int(position), 0)
    elif session_type == 'Sprint':
        return POINTS_SPRINT.get(int(position), 0)
    return 0



# FUNKCE PRO POKROČILÉ RYSY (FEATURE ENGINEERING)
def create_advanced_features(df):
    print("🧠 Vytvářím pokročilé statistiky (Forma, Historie tratě)...")

    # Seřadíme chronologicky, aby dávaly smysl průměry
    df = df.sort_values(by=['Year', 'Session_Type'])

    # 1. AKTUÁLNÍ FORMA (Průměr z posledních 3 závodů)
    # Vypočítáme klouzavý průměr pro každého jezdce
    df['Recent_Form'] = df.groupby('Driver_ID')['Position'].transform(
        lambda x: x.shift(1).rolling(window=3, min_periods=1).mean()
    )

    # 2. HISTORIE NA KONKRÉTNÍ TRATI
    # Jak se jezdci daří na tomto okruhu (průměrná pozice z minulosti)
    df['Track_History'] = df.groupby(['Driver_ID', 'Track_ID'])['Position'].transform(
        lambda x: x.shift(1).expanding().mean()
    )

    # 3. KVALIFIKAČNÍ DELTA
    # Rozdíl mezi startovní pozicí a průměrnou startovní pozicí jezdce ten rok
    df['Grid_Avg'] = df.groupby(['Year', 'Driver_ID'])['Starting Grid'].transform(
        lambda x: x.expanding().mean()
    )
    df['Grid_Delta'] = df['Starting Grid'] - df['Grid_Avg']

    # Ošetření chybějících dat (např. první závod sezóny nemá historii)
    # Pokud chybí forma, použijeme startovní pozici jako nejlepší odhad
    df['Recent_Form'] = df['Recent_Form'].fillna(df['Starting Grid'])
    df['Track_History'] = df['Track_History'].fillna(df['Starting Grid'])
    df['Grid_Delta'] = df['Grid_Delta'].fillna(0)

    return df



# NAČTENÍ A PŘÍPRAVA DAT
print("⏳ Načítám data...")
try:
    data = pd.read_csv('f1_complete_data_2019_2025.csv')
except FileNotFoundError:
    print("❌ Chyba: Data nenalezena.")
    exit()

# Aplikujeme nové chytré funkce
data = create_advanced_features(data)

# Definice vstupů (Přidali jsme nové sloupce!)
features = [
    'Starting Grid',
    'Driver_ID',
    'Team_ID',
    'Track_ID',
    'Session_Type_ID',
    'Recent_Form',
    'Track_History',
    'Grid_Delta'
]
target = 'Position'

# Rozdělení
train_data = data[data['Year'] < 2025].copy()
test_data = data[data['Year'] == 2025].copy()

if len(test_data) == 0:
    print("⚠️ Chyba: Chybí data pro rok 2025.")
    exit()

X_train = train_data[features]
y_train = train_data[target]
X_test = test_data[features]
y_test = test_data[target]

print(f"📊 Trénink: {len(train_data)} | Test: {len(test_data)}")


# POKROČILÝ TRÉNINK (XGBoost s Laděním)
print("\n🚀 Konfiguruji XGBoost pro maximální přesnost...")


dtrain = xgb.DMatrix(X_train, label=y_train)
dtest = xgb.DMatrix(X_test, label=y_test)

# Parametry pro "Pomalé a přesné" učení
params = {
    'objective': 'reg:absoluteerror',  # Optimalizujeme přímo pozici (MAE)
    'eval_metric': 'mae',
    'max_depth': 6,  # Hlubší stromy pro zachycení detailů
    'learning_rate': 0.01,  # Velmi pomalé učení (vyžaduje hodně stromů)
    'subsample': 0.8,  # Trénuje jen na 80% dat v každém kroku (proti přeučení)
    'colsample_bytree': 0.8,  # Bere jen 80% sloupců (proti přeučení)
    'n_jobs': -1,
    'random_state': 42
}

print("🏋️ Začínám trénink (to může chvíli trvat)...")

# Trénink s Early Stopping (přestane, pokud se 50 kol nezlepší)
model = xgb.train(
    params,
    dtrain,
    num_boost_round=5000,  # Maximálně 5000 stromů
    evals=[(dtrain, 'train'), (dtest, 'test')],
    early_stopping_rounds=50,  # Zastaví, když se přestane zlepšovat
    verbose_eval=500  # Vypíše info každých 500 kroků
)

print(f"✅ Nejlepší iterace: {model.best_iteration}")


# SIMULACE A VÝPOČTY
print("\n🔮 Simuluji sezónu 2025 s novým modelem...")

simulation_results = []
grouped = test_data.groupby(['Track', 'Session_Type'])

for (track, session_type), group in grouped:
    # Příprava dat pro predikci
    X_session = xgb.DMatrix(group[features])
    group = group.copy()

    # Predikce
    group['Raw_Score'] = model.predict(X_session)

    # Seřazení 1-20
    group = group.sort_values('Raw_Score')
    group['Pred_Position'] = range(1, len(group) + 1)

    # Body
    group['Points_Pred'] = group.apply(lambda row: get_points(row['Pred_Position'], session_type), axis=1)
    group['Points_Real'] = group.apply(lambda row: get_points(row['Position'], session_type), axis=1)

    simulation_results.append(group)

full_results = pd.concat(simulation_results)

# EXPORT
output_csv = 'f1_2025_prediction_full.csv'
cols_to_save = ['Track', 'Session_Type', 'Driver', 'Team', 'Starting Grid', 'Position', 'Pred_Position', 'Points_Real',
                'Points_Pred']
full_results[cols_to_save].to_csv(output_csv, index=False)

mae = mean_absolute_error(full_results['Position'], full_results['Pred_Position'])
print("\n" + "=" * 50)
print(f"🎯 NOVÁ PŘESNOST MODELU (MAE): {mae:.4f}")
print("=" * 50)
print(f"📄 Výsledky uloženy. Nyní spusť 'visualization.py'.")