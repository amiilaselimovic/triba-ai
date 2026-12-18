# Dnevnik odluka (DNEVNIK.md) 

## 16.12.2026: Reprezentacija table

- Razmatrano: matrica stanja svake tacke, ili lista trouglova + lista stranica + skup mrtvih tacaka.
- Izabrano: lista stranica i skup mrtvih tacaka. Sva pravila se svode na provjeru
  "nova stranica nema zajednicku tacku ni sa jednom starom", pa su stranice ono sto treba cuvati.
- Mrtve tacke se racunaju pri potezu preko gcd (lattice_points), pa je provjera
  "da li tacka smije biti vrh" samo pogled u skup.

## Nabrajanje poteza

- Naivno: za svaku trojku slobodnih tacaka provjeriti tri stranice. Ista duz se provjerava mnogo puta.
- Izabrano: prvo jednom provjeriti svaki par tacaka, pa trojku prihvatiti ako su sva tri para dobra.
- Problem: na praznoj tabli 20 x 20 ima oko 10 miliona trojki, pa nabrajanje svih poteza
  tu nije prakticno. To ce uticati na AI igraca (mora birati manji skup kandidata).

## Slucajni igrac

- Razmatrano: nabrojati sve poteze i izabrati jedan (presporo na velikim tablama).
- Izabrano: probati do 1000 slucajnih trojki, a tek ako nijedna nije dozvoljena, nabrojati sve.
  Svaki dozvoljeni potez je i dalje jednako vjerovatan.
- Seed: svaki igrac ima svoj random.Random(seed), da rezultati budu ponovljivi.
- Izmjereno: partija dva slucajna igraca na 20 x 20 traje oko 3 s.

## 18.12.2026
Solver za male table
Triba nema nerijesenog ishoda, pa je dovoljno znati da li je pozicija dobitna ili gubitna.
Izabrano: negamax s True/False, prekid cim se nadje dobitni potez (break), i memoizacija
po skupu odigranih trouglova (ista pozicija dobijena drugim redoslijedom racuna se jednom).

Strategija za neparne table
Tanki trougao preko srednje kolone (ili srednjeg reda) dijeli tablu na dvije simetricne
polovine; poslije toga prvi igrac kopira svaki potez protivnika preko sredine.