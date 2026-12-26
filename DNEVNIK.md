# Dnevnik odluka (DNEVNIK.md) 

## 16.12.2026: Reprezentacija table

  Razmatrano: matrica stanja svake tacke, ili lista trouglova + lista stranica + skup mrtvih tacaka.
  Izabrano: lista stranica i skup mrtvih tacaka. Sva pravila se svode na provjeru
  "nova stranica nema zajednicku tacku ni sa jednom starom", pa su stranice ono sto treba cuvati.
  Mrtve tacke se racunaju pri potezu preko gcd (lattice_points), pa je provjera
  "da li tacka smije biti vrh" samo pogled u skup.

## Nabrajanje poteza

  Naivno: za svaku trojku slobodnih tacaka provjeriti tri stranice. Ista duz se provjerava mnogo puta.
  Izabrano: prvo jednom provjeriti svaki par tacaka, pa trojku prihvatiti ako su sva tri para dobra.
  Problem: na praznoj tabli 20 x 20 ima oko 10 miliona trojki, pa nabrajanje svih poteza
  tu nije prakticno. To ce uticati na AI igraca (mora birati manji skup kandidata).

## Slucajni igrac

  Razmatrano: nabrojati sve poteze i izabrati jedan (presporo na velikim tablama).
  Izabrano: probati do 1000 slucajnih trojki, a tek ako nijedna nije dozvoljena, nabrojati sve.
  Svaki dozvoljeni potez je i dalje jednako vjerovatan.
  Seed: svaki igrac ima svoj random.Random(seed), da rezultati budu ponovljivi.
  Izmjereno: partija dva slucajna igraca na 20 x 20 traje oko 3 s.

## 18.12.2026
  Solver za male table
  Triba nema nerijesenog ishoda, pa je dovoljno znati da li je pozicija dobitna ili gubitna.
  Izabrano: negamax s True/False, prekid cim se nadje dobitni potez (break), i memoizacija
  po skupu odigranih trouglova (ista pozicija dobijena drugim redoslijedom racuna se jednom).

  Strategija za neparne table
  Tanki trougao preko srednje kolone (ili srednjeg reda) dijeli tablu na dvije simetricne
  polovine; poslije toga prvi igrac kopira svaki potez protivnika preko sredine.

## 19.12.2026

## Igra kao graf konflikata

  Ideja potez je dozvoljen tacno kad se ne dodiruje ni sa jednim postojecim trouglom,
  pa je legalnost odnos izmedju dva trougla. 
  Prednost: potez u pretrazi je jedna operacija nad bitmaskom, bez kopiranja table
  Provjereno testom: Grundy rezultat se slaze sa sporim solverom

## Sprague-Grundy i komponente

  Pred kraj partije graf se raspada na nezavisne dijelove; Grundy broj zbira je XOR dijelova.
  Razmatrano: samo pobjeda/poraz s prekidom. Na cijeloj praznoj tabli
  je to ponekad brze, ali u zavrsnici, gdje ima mnogo nezavisnih dijelova, Grundy je mnogo brzi.
  

## Kada tacna pretraga

  Prvi pokusaj: tacna pretraga kad je najvise 30 slobodnih tacaka. Na 20 x 20 AI je pobijedio
  samo 4/10 partija protiv slucajnog igraca.
  Mjerenje je pokazalo da se partija na 20 x 20 zavrsava s preko 100 slobodnih tacaka
  (zatvorene su unutar velikih trouglova), pa tacna pretraga nikad nije pocela.
  Izabrano: granica po broju dozvoljenih poteza (najvise 500). Rezultat 20/20.

## Sredina partije

  Kandidati: samo trouglovi unutar jednog kvadratica (4 po kvadraticu), jer ih ima malo
  (najvise 1444 na 20 x 20) i trose najmanje mjesta.
  Procjena: parnost pohlepno procijenjenog broja preostalih poteza (neparno = dobro za
  igraca na potezu). Alfa-beta s iterativnim produbljivanjem, 0,2 s po potezu.
  Poznata slabost: procjena ne vidi velike trouglove, pa AI rijetko gubi na 6 x 6.

## 26.12.2026

## Aplikacija

  Razmatrano: tkinter, pygame, web aplikacija.
  Izabrano: tkinter, jer dolazi s Pythonom (nema instalacije), a Canvas je dovoljan za
  tacke i trouglove. pygame bi trazio rucno pravljenje dugmadi i menija.
  Aplikacija ne sadrzi pravila: svaki potez provjerava Board.check_move, pa aplikacija
  ne moze dozvoliti nedozvoljen potez, a razlog odbijanja dolazi iz istog mjesta.
  AI racuna u posebnoj niti, da se prozor ne zamrzne; rezultat ide kroz queue u glavnu nit.
  Partija se cuva kao lista poteza; svaka pozicija se dobija ponovnim igranjem od pocetka.
  To je jednostavno i dovoljno brzo (najvise oko 100 poteza), a omogucava pregled
  potez po potez i ucitavanje partija iz eksperimenata.
  has_move ubrzan (legal_moves s limit=0), jer je na praznoj 20 x 20 trajao predugo.
