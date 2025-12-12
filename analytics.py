import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from sklearn.metrics import mean_absolute_error

# --- KONFIGURACE ---
INPUT_FILE = 'f1_2025_prediction_full.csv'
DIRS = ['graphs', 'tables', 'reports']

# Nastavení vzhledu
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)


def setup_directories():
    for d in DIRS:
        if not os.path.exists(d):
            os.makedirs(d)


def load_data():
    print("⏳ Načítám data...")
    if not os.path.exists(INPUT_FILE):
        print(f"❌ CHYBA: Soubor '{INPUT_FILE}' nenalezen. Spusť nejprve model.")
        exit()
    return pd.read_csv(INPUT_FILE)


def add_labels(ax, fmt='%d', fontsize=10):
    for container in ax.containers:
        ax.bar_label(container, fmt=fmt, padding=3, fontsize=fontsize, fontweight='bold')


# GENERÁTOR TABULEK
def generate_tables(df):
    print("📊 Generuji tabulky...")

    # A) ŠAMPIONÁT JEZDCŮ
    drivers = df.groupby('Driver')[['Points_Pred', 'Points_Real']].sum().sort_values('Points_Real', ascending=False)
    drivers['Rank_Real'] = range(1, len(drivers) + 1)
    drivers['Rank_AI'] = drivers['Points_Pred'].rank(ascending=False, method='min').astype(int)
    drivers['Diff_Rank'] = drivers['Rank_AI'] - drivers['Rank_Real']
    drivers['Diff_Points'] = drivers['Points_Pred'] - drivers['Points_Real']

    driver_teams = df[['Driver', 'Team']].drop_duplicates(subset=['Driver']).set_index('Driver')
    drivers = drivers.join(driver_teams)

    cols = ['Team', 'Rank_AI', 'Rank_Real', 'Diff_Rank', 'Points_Pred', 'Points_Real', 'Diff_Points']
    drivers[cols].to_csv('tables/01_drivers_standings.csv')

    # B) POHÁR KONSTRUKTÉRŮ
    teams = df.groupby('Team')[['Points_Pred', 'Points_Real']].sum().sort_values('Points_Real', ascending=False)
    teams['Rank_Real'] = range(1, len(teams) + 1)
    teams['Rank_AI'] = teams['Points_Pred'].rank(ascending=False, method='min').astype(int)
    teams['Diff_Rank'] = teams['Rank_AI'] - teams['Rank_Real']
    teams['Diff_Points'] = teams['Points_Pred'] - teams['Points_Real']

    cols_team = ['Rank_AI', 'Rank_Real', 'Diff_Rank', 'Points_Pred', 'Points_Real', 'Diff_Points']
    teams[cols_team].to_csv('tables/02_constructors_standings.csv')

    # C) POLE POSITIONS
    qualis = df[df['Session_Type'] == 'Quali']
    poles_real = qualis[qualis['Position'] == 1]['Driver'].value_counts()
    poles_pred = qualis[qualis['Pred_Position'] == 1]['Driver'].value_counts()
    poles_df = pd.DataFrame({'Realita': poles_real, 'Predikce AI': poles_pred}).fillna(0).sort_values('Realita',
                                                                                                      ascending=False)
    poles_df.to_csv('tables/03_pole_positions.csv')

    # D) VÍTĚZSTVÍ (Závod + Sprint)
    racing = df[df['Session_Type'].isin(['Race', 'Sprint'])]
    wins_real = racing[racing['Position'] == 1]['Driver'].value_counts()
    wins_pred = racing[racing['Pred_Position'] == 1]['Driver'].value_counts()
    wins_df = pd.DataFrame({'Realita': wins_real, 'Predikce AI': wins_pred}).fillna(0).sort_values('Realita',
                                                                                                   ascending=False)
    wins_df.to_csv('tables/04_total_wins.csv')

    # E) PÓDIA (Top 3)
    races = df[df['Session_Type'] == 'Race'].copy()
    podiums_real = races[races['Position'] <= 3]['Driver'].value_counts()
    podiums_pred = races[races['Pred_Position'] <= 3]['Driver'].value_counts()
    podiums_df = pd.DataFrame({'Realita': podiums_real, 'Predikce AI': podiums_pred}).fillna(0).sort_values('Realita',
                                                                                                            ascending=False)
    podiums_df.to_csv('tables/05_podiums.csv')

    return drivers, teams, poles_df, wins_df, podiums_df



# GENERÁTOR GRAFŮ
def generate_plots(df, drivers, teams, poles_df, wins_df, podiums_df):
    print("🎨 Generuji grafy...")

    # 1. Šampionát Jezdců (Top 20)
    top20 = drivers.head(20)
    ax = top20[['Points_Pred', 'Points_Real']].plot(kind='bar', width=0.8, color=['skyblue', 'orange'],
                                                    edgecolor='black')
    plt.title('Celkove poradi jezdcu (Top 20): Predikce vs Realita', fontsize=18)
    plt.ylabel('Body')
    plt.xticks(rotation=45, ha='right')
    add_labels(ax)
    plt.tight_layout()
    plt.savefig('graphs/01_drivers_championship.png')
    plt.close()

    # 2. Pohár konstruktérů
    ax = teams[['Points_Pred', 'Points_Real']].plot(kind='bar', width=0.8, color=['#FF5733', '#33FF57'],
                                                    edgecolor='black')
    plt.title('Pohar konstrukteru: Predikce vs Realita', fontsize=18)
    plt.ylabel('Body')
    plt.xticks(rotation=45, ha='right')
    add_labels(ax)
    plt.tight_layout()
    plt.savefig('graphs/02_constructors_championship.png')
    plt.close()

    # 3. Pole Positions
    poles_plot = poles_df[(poles_df['Realita'] > 0) | (poles_df['Predikce AI'] > 0)]
    ax = poles_plot.plot(kind='bar', color=['purple', 'cyan'], edgecolor='black')
    plt.title('Pocet Pole Positions (Kvalifikace): Predikce vs Realita', fontsize=18)
    plt.xticks(rotation=0)
    add_labels(ax)
    plt.tight_layout()
    plt.savefig('graphs/03_pole_positions.png')
    plt.close()

    # 4. Celková vítězství (Závody + Sprinty)
    wins_plot = wins_df[(wins_df['Realita'] > 0) | (wins_df['Predikce AI'] > 0)]
    ax = wins_plot.plot(kind='bar', color=['gold', 'silver'], edgecolor='black')
    plt.title('Celkovy pocet vitezstvi (Zavody + Sprinty): Predikce vs Realita', fontsize=18)
    plt.ylabel('Pocet vyher')
    plt.xticks(rotation=0)
    add_labels(ax)
    plt.tight_layout()
    plt.savefig('graphs/04_total_wins.png')
    plt.close()

    # 5. Pódia (Top 3)
    podiums_plot = podiums_df.head(10)
    ax = podiums_plot.plot(kind='bar', color=['#1f77b4', '#ff7f0e'], edgecolor='black')
    plt.title('Pocet podiovych umisteni (Top 3): Predikce vs Realita', fontsize=18)
    plt.ylabel('Pocet')
    plt.xticks(rotation=0)
    add_labels(ax)
    plt.tight_layout()
    plt.savefig('graphs/05_podiums.png')
    plt.close()


# GENERÁTOR EXPERTNÍHO REPORTU
def generate_text_report(df, drivers, teams):
    print("📝 Sepisuji vylepšený expertní report...")

    # 1. CELKOVÁ PŘESNOST
    overall_mae = mean_absolute_error(df['Position'], df['Pred_Position'])

    sessions = ['Race', 'Quali', 'Sprint']
    session_maes = {}
    for s in sessions:
        subset = df[df['Session_Type'] == s]
        if not subset.empty:
            session_maes[s] = mean_absolute_error(subset['Position'], subset['Pred_Position'])
        else:
            session_maes[s] = 0.0

    # 2. ANALÝZA JEZDCŮ (BEST & WORST)
    drivers['Abs_Diff_Pts'] = drivers['Diff_Points'].abs()
    drivers['Abs_Diff_Rank'] = drivers['Diff_Rank'].abs()

    d_best_pts = drivers.loc[drivers['Abs_Diff_Pts'].idxmin()]
    d_worst_pts = drivers.loc[drivers['Abs_Diff_Pts'].idxmax()]
    d_best_rank = drivers.loc[drivers['Abs_Diff_Rank'].idxmin()]
    d_worst_rank = drivers.loc[drivers['Abs_Diff_Rank'].idxmax()]

    # 3. ANALÝZA TÝMŮ (BEST & WORST) - NOVÉ!
    teams['Abs_Diff_Pts'] = teams['Diff_Points'].abs()
    teams['Abs_Diff_Rank'] = teams['Diff_Rank'].abs()

    t_best_pts = teams.loc[teams['Abs_Diff_Pts'].idxmin()]
    t_worst_pts = teams.loc[teams['Abs_Diff_Pts'].idxmax()]
    t_best_rank = teams.loc[teams['Abs_Diff_Rank'].idxmin()]
    t_worst_rank = teams.loc[teams['Abs_Diff_Rank'].idxmax()]

    # 4. MODEL BIAS (Miláčci vs Podceňovaní) - NOVÉ!
    # Diff_Points = Pred - Real.
    # Kladné = Model nadhodnotil (Miláček). Záporné = Model podhodnotil (Podceňovaný).
    bias_drivers = drivers.sort_values('Diff_Points', ascending=False)
    overrated = bias_drivers.head(1)  # Největší kladný rozdíl
    underrated = bias_drivers.tail(1)  # Největší záporný rozdíl

    # 5. ELITNÍ SHODA (Tier Accuracy) - NOVÉ!
    # Kolik z reálné Top 10 model taky dal do Top 10?
    real_top10 = set(drivers.head(10).index)
    ai_top10 = set(drivers.sort_values('Points_Pred', ascending=False).head(10).index)
    top10_match = len(real_top10.intersection(ai_top10))

    # 6. ANALÝZA ZÁVODŮ
    races = df[df['Session_Type'] == 'Race']
    race_mae = races.groupby('Track')[['Position', 'Pred_Position']].apply(
        lambda x: mean_absolute_error(x['Position'], x['Pred_Position'])
    ).sort_values()
    best_race = race_mae.idxmin()
    worst_race = race_mae.idxmax()

    # 7. PODIUM HIT RATE
    podium_hits = 0
    total_races = 0
    for track, group in races.groupby('Track'):
        real_top3 = set(group.sort_values('Position').head(3)['Driver'])
        pred_top3 = set(group.sort_values('Pred_Position').head(3)['Driver'])
        podium_hits += len(real_top3.intersection(pred_top3))
        total_races += 1
    avg_podium_hit = podium_hits / total_races if total_races > 0 else 0

    # ZÁPIS
    with open('reports/final_expert_analysis.txt', 'w', encoding='utf-8') as f:
        f.write("🏎️ EXPERTNÍ ANALÝZA PŘESNOSTI MODELU (F1 2025)\n")
        f.write("=================================================\n\n")

        f.write("1. CELKOVÁ PŘESNOST MODELU (MAE)\n")
        f.write(f"   🔹 Celková chyba modelu: {overall_mae:.2f} pozic\n")
        f.write(f"   🔹 Přesnost v Závodech:  {session_maes.get('Race', 0):.2f} pozic\n")
        f.write(f"   🔹 Přesnost v Kvalifikaci: {session_maes.get('Quali', 0):.2f} pozic\n")
        f.write(f"   🔹 Přesnost ve Sprintech: {session_maes.get('Sprint', 0):.2f} pozic\n\n")

        f.write("2. HODNOCENÍ PŘESNOSTI - JEZDCI\n")
        f.write(
            f"   ✅ Nejpřesnější trefa (Body):   {d_best_pts.name} (Odchylka jen {int(d_best_pts['Diff_Points']):+d} b.)\n")
        f.write(
            f"   ❌ Největší omyl (Body):        {d_worst_pts.name} (Odchylka {int(d_worst_pts['Diff_Points']):+d} b.)\n")
        f.write(
            f"   ✅ Nejpřesnější trefa (Pozice): {d_best_rank.name} (Odchylka {int(d_best_rank['Diff_Rank']):+d} pozic)\n")
        f.write(
            f"   ❌ Největší omyl (Pozice):      {d_worst_rank.name} (Odchylka {int(d_worst_rank['Diff_Rank']):+d} pozic)\n\n")

        f.write("3. HODNOCENÍ PŘESNOSTI - TÝMY (KONSTRUKTÉŘI)\n")
        f.write(
            f"   ✅ Nejpřesnější trefa (Body):   {t_best_pts.name} (Odchylka jen {int(t_best_pts['Diff_Points']):+d} b.)\n")
        f.write(
            f"   ❌ Největší omyl (Body):        {t_worst_pts.name} (Odchylka {int(t_worst_pts['Diff_Points']):+d} b.)\n")
        f.write(
            f"   ✅ Nejpřesnější trefa (Pozice): {t_best_rank.name} (Odchylka {int(t_best_rank['Diff_Rank']):+d} pozic)\n")
        f.write(
            f"   ❌ Největší omyl (Pozice):      {t_worst_rank.name} (Odchylka {int(t_worst_rank['Diff_Rank']):+d} pozic)\n\n")

        f.write("4. PSYCHOLOGIE MODELU (BIAS)\n")
        f.write(
            f"   ❤️  MILÁČEK MODELU (Nejvíce přeceněný): {overrated.index[0]} (Model čekal o {int(overrated['Diff_Points'].iloc[0])} bodů víc)\n")
        f.write(
            f"   💔  PODCEŇOVANÝ HRDINA (Největší překvapení): {underrated.index[0]} (Získal o {abs(int(underrated['Diff_Points'].iloc[0]))} bodů víc, než model čekal)\n\n")

        f.write("5. ELITNÍ SHODA (TIER ACCURACY)\n")
        f.write(f"   🎯 Model správně identifikoval {top10_match} z 10 jezdců v TOP 10.\n")
        f.write(f"      (To ukazuje, zda model chápe, kdo patří do špičky, i když netrefí přesné pořadí.)\n\n")

        f.write("6. ANALÝZA ZÁVODŮ\n")
        f.write(
            f"   🏆 NOSTRADAMUS AWARD (Nejlépe predikovaný): GP {best_race} (Chyba jen {race_mae[best_race]:.2f} poz.)\n")
        f.write(
            f"   💥 CHAOS AWARD (Nejhůře predikovaný):       GP {worst_race} (Chyba {race_mae[worst_race]:.2f} poz.)\n")

        f.write("7. SCHOPNOST ODHADNOUT 'BEDNU' (TOP 3)\n")
        f.write(f"   Průměrně model uhodl {avg_podium_hit:.1f} ze 3 jezdců na pódiu.\n")


def main():
    setup_directories()
    df = load_data()
    drivers, teams, poles, wins, podiums = generate_tables(df)
    generate_plots(df, drivers, teams, poles, wins, podiums)
    generate_text_report(df, drivers, teams)
    print("\n✅ HOTOVO! Všechny výstupy byly vygenerovány.")
    print("   📂 Tabulky: /tables")
    print("   📂 Grafy:   /graphs")
    print("   📂 Report:  /reports/final_expert_analysis.txt")


if __name__ == "__main__":
    main()