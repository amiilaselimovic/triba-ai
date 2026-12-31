## Projekat: Igrač za igru Triba

## Instalacija
  Potreban je Python 3.12 ili noviji (s tkinterom, koji dolazi uz Python na Windowsu).

  python -m venv venv
  venv\Scripts\activate
  pip install -r requirements.txt
  Na Linuxu i macOS-u se venv aktivira sa source venv/bin/activate. Sve komande ispod se pokreću iz glavnog foldera projekta, s aktiviranim venv-om.

## Testovi
  python -m pytest
  Treba proći 46 testova.

## Aplikacija
  python -m app.main
  Igrači: za igrača 1 i igrača 2 bira se Čovjek, AI ili Slučajni, pa se može igrati čovjek protiv AI-ja, AI protiv AI-ja i čovjek protiv čovjeka. "AI sekundi po potezu" je vrijeme razmišljanja AI-ja.
  Potez: klik na tri tačke. Klik na već izabranu tačku poništava izbor. Nedozvoljen potez se odbija, uz razlog.
  Posebna ploča: izabrati dimenzije i kliknuti "Nova partija", uključiti "Izbacivanje tačaka", kliknuti tačke koje se izbacuju, pa isključiti. Tačke se mogu izbacivati samo prije prvog poteza.
  Pregled partije: dugmad ⏮ ◀ ▶ ⏭ pod tablom.
  Snimanje: "Snimi partiju" i "Učitaj partiju" (JSON). Porazi iz eksperimenata se mogu otvoriti na isti način.
  Partija u konzoli
  python play_console.py 6 6 42
  Slučajni igrač protiv slučajnog (redovi, kolone, seed).

## Eksperimenti
  Svi rezultati se snimaju u experiments/results/. AI u eksperimentima ograničava broj pozicija po potezu (20000), a ne vrijeme, pa ista komanda daje iste brojeve na svakom računaru.

  --workers je broj partija koje se igraju paralelno. Preporuka je broj jezgara minus 1 (python -c "import os; print(os.cpu_count())"). Broj ne utiče na rezultate, samo na trajanje. Rezultati u radu su dobijeni sa --workers 15.

  Eksperiment	  Komanda	 Rezultat
  protiv slučajnog igrača	python -m experiments.vs_random 20 20 1000 --workers 15 (isto za 10 10 i 6 6)	vs_random_RxC.csv, porazi u losses_RxC/
  analiza jednog poraza	python -m experiments.analyze_loss experiments/results/losses_6x6/partija_136.json	ispis na ekran
  analiza svih poraza (PowerShell)	vidi ispod	analiza_6x6.txt, analiza_10x10.txt
  table s neparnom dimenzijom	python -m experiments.odd_boards --workers 15	odd_small.csv, odd_large.csv
  snaga prema broju pozicija	python -m experiments.strength 8 8 100 --workers 15	strength_8x8.csv
  Tačno rješenje malih tabli	python -m experiments.solve_small	solve_small.csv
  Brza provjera AI protiv slučajnog	python -m experiments.quick_check 10 10 20	ispis na ekran
  Ako se vs_random prekine, ista komanda nastavlja gdje je stala.

  Analiza svih poraza na jednoj tabli (PowerShell):
  Get-ChildItem experiments\results\losses_6x6\*.json | ForEach-Object { "=== $($_.Name)"; python -m experiments.analyze_loss $_.FullName } | Out-File -Encoding utf8 experiments\results\analiza_6x6.txt

## Glavni rezultati 
   Tabla	AI prvi	AI drugi
   6 × 6	487/500	490/500
   10 × 10	498/500	499/500
   20 × 20	500/500	500/500

Struktura
triba/
  geometry.py            geometrija na cijelim brojevima (sječenje i dodir duži)
  board.py               tabla, pravila i dozvoljeni potezi
  players/
    random_player.py     slučajni igrač
    solver.py            potpuna pretraga za male table
    graph.py             graf konflikata i Grundy brojevi
    ai_player.py         AI igrač: simetrija, tačna pretraga, alfa-beta
app/main.py              aplikacija (tkinter)
play_console.py          partija u konzoli
experiments/             skripte za eksperimente, results/ s rezultatima
tests/                   testovi (pytest)
DNEVNIK.md               dnevnik odluka
IZJAVA_AI.md             izjava o upotrebi AI alata

