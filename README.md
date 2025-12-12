# 🏎️ Predikce sezóny F1 2025 pomocí Strojového učení

Tento projekt byl vypracován jako **dobrovolný úkol do předmětu AP7SU** 

Cílem projektu je využít historická data Formule 1 (2019–2024) k natrénování modelu strojového učení (XGBoost), který následně **nasimuluje a předpoví kompletní výsledky sezóny 2025**. Projekt porovnává predikce umělé inteligence s "reálnými" výsledky (z poskytnutého datasetu pro rok 2025) a analyzuje přesnost modelu.

---

## 📂 Zdroj dat

Data použitá v tomto projektu pocházejí z veřejně dostupného repozitáře na GitHubu, který obsahuje detailní výsledky závodů, kvalifikací a sprintů.

* **Zdroj:** [GitHub - formula1-datasets](https://github.com/toUpperCase78/formula1-datasets/tree/master)
* **Rozsah:** Sezóny 2019 až 2025.

---

## 🛠️ Architektura a Moduly

Projekt je tvořen automatizovanou pipeline skládající se ze čtyř kroků:

### 1. `data_prep.py` (ETL a Čištění dat)
Tento skript zajišťuje komplexní přípravu dat před tréninkem. Protože se názvy týmů v F1 často mění, je nutné data sjednotit, aby model chápal kontinuitu.
* **Načítání:** Automaticky vyhledává a načítá CSV soubory pro závody, kvalifikace a sprinty napříč sezónami 2019–2025.
* **Sjednocení týmů (Mapping):** Řeší rebrandign stájí. Například historická data pro *Toro Rosso* a *AlphaTauri* jsou převedena na **Racing Bulls**, stejně tak *Renault* na *Alpine* nebo *Racing Point* na *Aston Martin*. Bez tohoto kroku by model považoval každý název za jiný tým.
* **Ošetření chyb:** Doplňuje chybějící hodnoty (např. startovní pozice) a kóduje kategorické proměnné (Jezdci, Tratě) na číselné ID pro potřeby modelu.
* **Výstup:** Vytváří trénovací dataset `f1_complete_data_2019_2025.csv`.

### 2. `model_xgboost.py` (Trénink a Simulace)
Jádro projektu využívající silný algoritmus **Gradient Boosting Regressor** (`xgboost`).
* **Feature Engineering:** Model se učí na základě vstupů jako je *Jezdec, Tým, Trať, Startovní pozice a Typ session (Závod/Sprint)*.
* **Trénink:** Model se trénuje na historických datech (2019–2024), kde se učí vzorce výkonnosti jednotlivých kombinací jezdec-auto.
* **Simulace sezóny 2025:** Skript nenačítá jen výsledky, ale **simuluje** každý závod zvlášť. Pro každou Velkou cenu 2025 model predikuje pořadí všech jezdců.
* **Bodování:** Na základě predikovaného pořadí skript aplikuje oficiální bodovací systém F1 (25 bodů za výhru, 8 bodů za sprint atd.) a počítá virtuální tabulky šampionátu.
* **Výstup:** Soubor `f1_2025_prediction_full.csv` s kompletní simulací.

### 3. `analytics.py` (Analýza, Reporty a Vizualizace)
Tento modul zpracovává výsledky simulace a vytváří kompletní výstupy.
* **Agregace:** Sčítá body pro jezdce i týmy, počítá statistiky vítězství a pódií.
* **Expertní analýza:** Generuje textový report `final_expert_analysis.txt` v adresáři `reports/`, který obsahuje slovní hodnocení přesnosti modelu, identifikaci největších překvapení ("Skokani roku") a analýzu chybovosti (MAE).
* **Export:** Ukládá finální CSV tabulky do složky `tables/` a vykresluje grafy do složky `graphs/`

### 4. `main.py` (Spouštěč)
Spouští postupně celou pipeline (`data_prep` -> `model_xgboost` -> `analytics`), čímž zajistí kompletní přegenerování výsledků jedním příkazem.

---

## 📊 Výsledky a Statistiky (Sezóna 2025)

Níže jsou uvedeny finální statistiky porovnávající predikci AI s reálnými daty.

### 🏆 Šampionát jezdců (Driver Standings)
*Porovnání celkového bodového zisku a umístění.*

| Jezdec | Tým | Rank AI | Rank Real | Změna | Body AI | Body Real | Rozdíl Bodů |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Lando Norris** | McLaren | 2 | **1** | ▲ 1 | 436 | 423 | +13 |
| **Max Verstappen** | Red Bull Racing | 1 | **2** | ▼ -1 | 509 | 421 | +88 |
| **Oscar Piastri** | McLaren | 3 | **3** | = 0 | 423 | 410 | +13 |
| **George Russell** | Mercedes | 4 | **4** | = 0 | 349 | 319 | +30 |
| **Charles Leclerc** | Ferrari | 5 | **5** | = 0 | 286 | 242 | +44 |
| **Lewis Hamilton** | Ferrari | 7 | **6** | ▲ 1 | 162 | 156 | +6 |
| **Kimi Antonelli** | Mercedes | 6 | **7** | ▼ -1 | 169 | 150 | +19 |
| **Alexander Albon** | Williams | 16 | **8** | ▲ 8 | 8 | 73 | -65 |
| **Carlos Sainz** | Williams | 11 | **9** | ▲ 2 | 39 | 64 | -25 |
| **Fernando Alonso** | Aston Martin | 9 | **10** | ▼ -1 | 71 | 56 | +15 |
| **Isack Hadjar** | Racing Bulls | 8 | **11** | ▼ -3 | 72 | 51 | +21 |
| **Nico Hulkenberg** | Kick Sauber | 18 | **12** | ▲ 6 | 2 | 51 | -49 |
| **Oliver Bearman** | Haas | 14 | **13** | ▼ -1 | 9 | 41 | -32 |
| **Liam Lawson** | Racing Bulls | 10 | **14** | ▼ -4 | 43 | 38 | +5 |
| **Esteban Ocon** | Haas | 18 | **15** | ▲ 3 | 2 | 38 | -36 |
| **Lance Stroll** | Aston Martin | 17 | **16** | ▼ -1 | 5 | 33 | -28 |
| **Yuki Tsunoda** | Red Bull Racing | 12 | **17** | ▼ -5 | 32 | 33 | -1 |
| **Pierre Gasly** | Alpine | 13 | **18** | ▼ -5 | 14 | 22 | -8 |
| **Gabriel Bortoleto** | Kick Sauber | 14 | **19** | ▼ -5 | 9 | 19 | -10 |
| **Jack Doohan** | Alpine | 20 | **20** | = 0 | 0 | 0 | 0 |
| **Franco Colapinto** | Alpine | 20 | **21** | ▲ 1 | 0 | 0 | 0 |

![Drivers Championship](graphs/01_drivers_championship.png)

### 🔧 Pohár konstruktérů (Constructors Standings)

| Tým | Rank AI | Rank Real | Změna | Body AI | Body Real | Rozdíl Bodů |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **McLaren** | 1 | **1** | = 0 | 859 | 833 | +26 |
| **Mercedes** | 3 | **2** | ▲ 1 | 518 | 469 | +49 |
| **Red Bull Racing** | 2 | **3** | ▼ -1 | 533 | 451 | +82 |
| **Ferrari** | 4 | **4** | = 0 | 448 | 398 | +50 |
| **Williams** | 7 | **5** | ▲ 2 | 47 | 137 | -90 |
| **Racing Bulls** | 5 | **6** | ▼ -1 | 123 | 92 | +31 |
| **Aston Martin** | 6 | **7** | ▼ -1 | 76 | 89 | -13 |
| **Haas** | 9 | **8** | ▲ 1 | 11 | 79 | -68 |
| **Kick Sauber** | 9 | **9** | = 0 | 11 | 70 | -59 |
| **Alpine** | 8 | **10** | ▼ -2 | 14 | 22 | -8 |

![Constructors Championship](graphs/02_constructors_championship.png)

### 🥇 Celková vítězství (Total Wins)
*Počet výher v hlavních závodech i sprintech.*

| Jezdec | Realita (Výhry) | Predikce AI (Výhry) |
| :--- | :---: | :---: |
| **Max Verstappen** | 10 | 15 |
| **Lando Norris** | 9 | 7 |
| **Oscar Piastri** | 8 | 6 |
| **George Russell** | 2 | 1 |
| **Lewis Hamilton** | 1 | 0 |
| **Charles Leclerc** | 0 | 1 |

![Total Wins](graphs/04_total_wins.png)

### ⏱️ Pole Positions
*Vítězství v kvalifikaci.*

| Jezdec | Realita (PP) | Predikce AI (PP) |
| :--- | :---: | :---: |
| **Max Verstappen** | 8 | 19 |
| **Lando Norris** | 7 | 2 |
| **Oscar Piastri** | 6 | 0 |
| **George Russell** | 2 | 0 |
| **Charles Leclerc** | 1 | 3 |

![Pole Positions](graphs/03_pole_positions.png)


### 🍾 Pódiová umístění (Top 3)
*Počet umístění na stupních vítězů.*

| Jezdec | Realita (Pódia) | Predikce AI (Pódia) |
| :--- | :---: | :---: |
| **Lando Norris** | 18 | 16 |
| **Oscar Piastri** | 16 | 16 |
| **Max Verstappen** | 15 | 18 |
| **George Russell** | 9 | 13 |
| **Charles Leclerc** | 7 | 5 |
| **Kimi Antonelli** | 3 | 3 |
| **Carlos Sainz** | 2 | 0 |
| **Isack Hadjar** | 1 | 0 |
| **Nico Hulkenberg** | 1 | 0 |
| **Liam Lawson** | 0 | 1 |

![Podiums](graphs/05_podiums.png)

---

## 🧐 Expertní Analýza Přesnosti Modelu

Hloubkové vyhodnocení chování modelu na sezóně 2025.

### 1. Celková přesnost modelu (MAE)
Průměrná odchylka v počtu pozic (nižší je lepší).
* **Celková chyba modelu:** 3.66 pozic
* **Přesnost v Závodech:** 3.57 pozic
* **Přesnost v Kvalifikaci:** 3.74 pozic
* **Přesnost ve Sprintech:** 3.88 pozic

### 2. Hodnocení přesnosti - Jezdci
* **✅ Nejpřesnější trefa (Body):** Jack Doohan (Odchylka jen +0 b.)
* **❌ Největší omyl (Body):** Max Verstappen (Odchylka +88 b. – model ho silně přecenil)
* **✅ Nejpřesnější trefa (Pozice):** Oscar Piastri (Odchylka +0 pozic)
* **❌ Největší omyl (Pozice):** Alexander Albon (Odchylka +8 pozic)

### 3. Hodnocení přesnosti - Týmy
* **✅ Nejpřesnější trefa (Body):** Alpine (Odchylka jen -8 b.)
* **❌ Největší omyl (Body):** Williams (Odchylka -90 b.)
* **✅ Nejpřesnější trefa (Pozice):** McLaren (Odchylka +0 pozic)
* **❌ Největší omyl (Pozice):** Williams (Odchylka +2 pozic)

### 4. Psychologie modelu (Bias)
* **❤️ Miláček modelu (Nejvíce přeceněný):** Max Verstappen (Model čekal o 88 bodů víc, než získal).
* **💔 Podceňovaný hrdina (Největší překvapení):** Alexander Albon (Získal o 65 bodů víc, než model čekal).

### 5. Elitní shoda (Tier Accuracy)
* **🎯 8 z 10:** Model správně identifikoval 8 z 10 jezdců, kteří skončili v TOP 10. To ukazuje, že model dobře chápe rozložení sil na špičce.

### 6. Analýza závodů
* **🏆 Nostradamus Award (Nejlépe predikovaný):** GP Japan (Chyba jen 1.50 pozice na jezdce).
* **💥 Chaos Award (Nejhůře predikovaný):** GP Netherlands (Chyba 5.95 pozice – pravděpodobně ovlivněno deštěm/nehodami).

### 7. Schopnost odhadnout 'bednu'
* Průměrně model uhodl **2.1 ze 3** jezdců na pódiu.

---

## 🚀 Jak spustit projekt

Pro kompletní spuštění stačí nainstalovat závislosti a spustit hlavní skript:

```bash
# 1. Instalace knihoven
pip install pandas numpy scikit-learn xgboost matplotlib seaborn

# 2. Spuštění pipeline
python main.py
```

## 🧐 Závěrečné vyhodnocení modelu

Model dosáhl celkové průměrné chyby **3.66 pozice** na závod.

1.  **Setrvačnost (Red Bull Bias):** Model silně nadhodnotil Maxe Verstappena (+88 bodů, +11 Pole Positions). Důvodem je trénink na datech 2022/23, kdy Red Bull dominoval. Model nedokázal plně predikovat vyrovnání pole v roce 2025.
2.  **Slepé místo (Williams):** Největším selháním byl Alexander Albon (+65 bodů v realitě oproti predikci). Model pracující s historií nedokázal odhalit technický skok týmu Williams.
3.  **Přesnost na špičce:** U McLarenu a Ferrari byl model extrémně přesný (rozdíl u Norrise jen 13 bodů, u Leclerca stejná pozice).

**Závěr:** XGBoost se osvědčil pro predikci stabilních výkonů, ale hůře reaguje na náhlé technické změny (skoková zlepšení týmů).

---