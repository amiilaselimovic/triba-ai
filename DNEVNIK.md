# Dnevnik odluka 

## 15.12.2026: Jezik i alati
  Razmatrano: Python, C++
  Odabran je Python zbog brzog razvoja, čitljivog koda i ugrađenih alata koji su direktno odgovarali zahtjevima igre. Glavna mana jezika je sporost.
  Razmatrano: pytest, unittest
  Odabran je pytest jer omogućava pisanje kratkih i preglednih testova pomoću običnih funkcija i naredbe assert, uz vrlo jasan ispis u slučaju greške. Kao alternativa razmatran je ugrađeni unittest, ali je odbačen jer zahtijeva pisanje klasa i više koda.

## Cjelobrojna geometrija
  Razmatrano: računanje presjeka duži s decimalnim brojevima (float) ili samo s cijelim brojevima.
  Izabrano: samo cijeli brojevi (vektorski proizvod). Sve tačke su na mreži, pa je sve cjelobrojno,
  a float bi mogao pogrešno zaključiti da li tačka leži tačno na stranici. 
  Pravila igre svode se na: novi trougao ne smije imati nijednu zajedničku tačku sa stranicama
  postojećih trouglova. Zato je ključna funkcija koja provjerava da li dvije duži imaju zajedničku tačku.


## 16.12.2026: Reprezentacija table

  Razmatrano: matrica stanja svake tačke, ili lista trouglova + lista stranica + skup mrtvih tačaka.
  Izabrano: lista stranica i skup mrtvih tačaka. Sva pravila se svode na provjeru
  "nova stranica nema zajedničku tačku ni sa jednom starom", pa su stranice ono sto treba čuvati.
  Mrtve tacke se računaju pri potezu preko gcd (lattice_points), pa je provjera
  "da li tačka smije biti vrh" samo pogled u skup.

## Nabrajanje poteza

  Naivno: za svaku trojku slobodnih tacaka provjeriti tri stranice. Ista duž se provjerava mnogo puta.
  Izabrano: prvo jednom provjeriti svaki par tačaka, pa trojku prihvatiti ako su sva tri para dobra.
  Problem: na praznoj tabli 20 x 20 ima oko 10 miliona trojki, pa nabrajanje svih poteza
  tu nije prakticno. To će uticati na AI igraca (mora birati manji skup kandidata).

## Slucajni igrac

  Razmatrano: nabrojati sve poteze i izabrati jedan (presporo na velikim tablama).
  Izabrano: probati do 1000 slucajnih trojki, a tek ako nijedna nije dozvoljena, nabrojati sve.
  Svaki dozvoljeni potez je i dalje jednako vjerovatan.
  Seed: svaki igrac ima svoj random.Random(seed), da rezultati budu ponovljivi.
  Izmjereno: partija dva slučajna igraca na 20 x 20 traje oko 3 s.

## 18.12.2026
  Solver za male table
  Triba nema nerijesenog ishoda, pa je dovoljno znati da li je pozicija dobitna ili gubitna.
  Izabrano: negamax s True/False, prekid čim se nadje dobitni potez (break), i memoizacija
  po skupu odigranih trouglova (ista pozicija dobijena drugim redoslijedom računa se jednom).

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

## 29.12.2026

  Odluka: U eksperimentima AI ne ograničava vrijeme, nego broj pozicija (node_limit = 20000).
  Razlog: Zadatak traži da se svaki broj može ponovo dobiti. S vremenskim ograničenjem rezultat zavisi od brzine računara. Aplikacija i dalje koristi vrijeme (0,2 s).
  Alternativa: fiksna dubina pretrage. Odbijena jer tačna pretraga nema dubinu, a broj pozicija ograničava oba dijela AI-ja na isti način.
  Odluka: Porazi se snimaju kao JSON u formatu aplikacije, a analiziraju tačnom pretragom (analyze_loss.py).
  Razlog: Zadatak traži da se svaki poraz pogleda i objasni; ovako se vidi tačan potez greške.

## 30.12.2026.
  Rezultat: 6 × 6: 23 poraza, 10 × 10: 3, 20 × 20: 0. Svi porazi su u prelazu između procjene i tačnog računa.
  Odluka: 20000 pozicija ostaje. 100000 daje malo bolji rezultat na 6 × 6, ali je 3 puta sporije na 20 × 20.
  Odluka: Za treci eksperiment izabrana snaga prema broju pozicija, jer obrazlaže izbor iz prvog eksperimenta.