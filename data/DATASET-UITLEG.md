# Dataset 13: AdeKUS keuzevakken-advies

Bij de opdracht hoort de opdrachtpagina "13. AdeKUS" op de cursussite (Python, Beroepsproduct, Onderwerpen). Daar staat wat de bot moet doen. Hier staat wat in de data zit.

## Bestanden

| Bestand | Inhoud |
| ------- | ------ |
| `studenten.csv` | 3000 studenten, met de kolommen van de opdrachtpagina (compact formaat) |
| `studenten_breed.csv` | Dezelfde 3000 studenten, maar met één kolom per basisvak en één kolom per interesse (makkelijker voor `sklearn`) |
| `keuzevakken.csv` | De 18 keuzevakken met beschrijving, interesse, niveau en voorkennis |
| `keuzes_historie.csv` | Historie: 3200 keuzes in 4 semesters (2025-1 tot en met 2026-2) |
| `keuzevakken_2026.csv` | De lijst met 19 keuzevakken vanaf 2026-1 (met het nieuwe vak) |

De opdrachtpagina vraagt minimaal 150 studenten en 15 vakken. Jullie krijgen meer, zodat je een goede train/test-split kunt maken. Je mag ook een deel gebruiken.

## Kolommen

### studenten.csv (3000 rijen)

| Kolom | Betekenis |
| ----- | --------- |
| `student_id` | Anoniem nummer, S0001 t/m S3000 |
| `opleiding` | Informatica, Bedrijfskunde of Economie |
| `vak_cijfers` | Behaalde basisvakken met cijfer, als tekst: `Statistiek:8;Programmeren:7;Wiskunde:6.5`. Vakken gescheiden door `;`, cijfer na `:`. Cijfer op schaal 1 tot 10, met een punt als decimaalteken. 1 tot 6 vakken per student |
| `interesse` | 1 tot 3 interesses gescheiden door `;`, bijvoorbeeld `data;software`. Vaste lijst: data, software, bedrijfskunde, gezondheid, economie, security |
| `gekozen_vak` | Het keuzevak dat de student koos (een van de 18). Dit is het label waarmee je je bot meet |
| `tevredenheid` | Cijfer 1 tot 5 van de student achteraf (1 = zeer ontevreden, 5 = zeer tevreden) |

### studenten_breed.csv (3000 rijen, 21 kolommen)

- `student_id`, `opleiding`: zoals hierboven.
- 11 kolommen met de naam van een basisvak (`Bedrijfsrecht`, `Boekhouden`, `Inleiding Informatica`, `Macro-economie`, `Management`, `Marketing`, `Micro-economie`, `Netwerken`, `Programmeren`, `Statistiek`, `Wiskunde`): het cijfer, of **leeg** als de student dit vak niet behaald heeft. Je moet zelf bepalen wat je met die lege waarden doet (zie "Let op bij het modelleren").
- 6 kolommen `interesse_data`, `interesse_software`, `interesse_bedrijfskunde`, `interesse_gezondheid`, `interesse_economie`, `interesse_security`: 1 als de student die interesse koos, anders 0.
- `gekozen_vak`, `tevredenheid`: zoals hierboven.

### keuzevakken.csv (18 rijen)

| Kolom | Betekenis |
| ----- | --------- |
| `vak` | Naam van het keuzevak |
| `beschrijving` | Een zin uitleg |
| `passende_interesse` | Interesse(s) die bij het vak passen, gescheiden door `;` |
| `niveau` | `basis` of `gevorderd` |
| `voorkennis` | Basisvakken die handig zijn, gescheiden door `;` |

## Aantallen (studenten.csv)

- Studenten: 3000 (Informatica 1158, Bedrijfskunde 1045, Economie 797).
- Aantal behaalde vakken per student: 1 tot 6. Er zijn 164 studenten met 1 of 2 vakken (5,5%). Die zijn er bewust: dit is de situatie "te weinig gegevens" van de opdrachtpagina.
- Aantal interesses: 1: 1197, 2: 1237, 3: 566 studenten.
- Tevredenheid: 1: 2, 2: 47, 3: 657, 4: 1600, 5: 694.
- Keuzevakken: 18. Elk vak is minstens 96 keer gekozen en hoogstens 274 keer. De aantallen per vak lopen dus uiteen (zie `gekozen_vak.value_counts()`).
- Cijfers liggen tussen 4,0 en 10. De meeste cijfers liggen tussen 5,5 en 8,5.

## Basisvakken per opleiding

Een student heeft alleen vakken uit het eigen pakket gehaald:

- Informatica: Statistiek, Programmeren, Wiskunde, Inleiding Informatica, Netwerken, Management.
- Bedrijfskunde: Marketing, Boekhouden, Statistiek, Management, Bedrijfsrecht, Macro-economie.
- Economie: Micro-economie, Macro-economie, Statistiek, Wiskunde, Boekhouden, Management.

Daardoor mist een student soms de voorkennis van een keuzevak. Ook kan een student een keuzevak kiezen van een andere richting. Dit is bewust zo.

## Hoe is de data gemaakt?

De data is met een Python-script opgebouwd, per student:

1. De opleiding wordt willekeurig gekozen (Informatica het vaakst, daarna Bedrijfskunde, dan Economie).
2. Elke student krijgt een eigen aanleg. Daaruit volgen de cijfers: een student met veel aanleg haalt gemiddeld hogere cijfers, met willekeurige variatie per vak.
3. Een klein deel van de studenten krijgt maar 1 of 2 vakken, de rest 3 tot 6. De vakken komen uit het pakket van de opleiding.
4. De interesses worden getrokken uit de vaste lijst. De kans op een interesse hangt af van de opleiding: een student Informatica kiest vaker data, software of security.
5. De keuze van het keuzevak volgt regels. Een vak scoort hoger als het past bij de interesses van de student, als het past bij de opleiding en als de student de voorkennis heeft gehaald. Bij hoge cijfers voor de voorkennis kiest een student vaker een gevorderd vak, bij lagere cijfers vaker een basisvak. Daarbovenop komt willekeurige variatie, dus de keuze is nooit helemaal voorspelbaar.
6. De tevredenheid is hoger als het vak past bij de interesse en bij de cijfers van de student, met willekeurige variatie.

Je mag deze beschrijving gebruiken (in je eigen woorden) in je verslag.

## Historische data (2 jaar)

Naast de basisdata is er een historie van twee jaar.

### keuzes_historie.csv (3200 rijen)

| Kolom | Betekenis |
| ----- | --------- |
| `student_id` | Anoniem nummer met prefix H: H0001 t/m H2300. Een terugkerende student houdt hetzelfde nummer |
| `semester` | `2025-1`, `2025-2`, `2026-1` of `2026-2` (tekst) |
| `opleiding` | Informatica, Bedrijfskunde of Economie |
| `vak_cijfers` | Behaalde basisvakken **tot dat semester**, zelfde formaat als in `studenten.csv`. Bij een terugkerende student komen er vakken bij |
| `interesse` | 1 tot 3 interesses (blijft gelijk bij een terugkerende student) |
| `gekozen_vak` | Het keuzevak dat de student dit semester koos |
| `tevredenheid` | Cijfer 1 tot 5 achteraf |

### keuzevakken_2026.csv (19 rijen)

Dezelfde kolommen als `keuzevakken.csv`. Vanaf 2026-1 is er een nieuw keuzevak: **AI en ethiek** (eerlijkheid, privacy en verantwoord gebruik van AI; interesse data en software; niveau basis; voorkennis Statistiek). `keuzevakken.csv` is niet aangepast en heeft dus nog 18 vakken.

### Aantallen

- 3200 rijen, 800 per semester, van 2300 verschillende studenten.
- In 2025-1 zijn alle 800 studenten nieuw. In de andere drie semesters zijn 500 studenten nieuw en 300 terugkerend. Een terugkerende student houdt zijn `student_id`, opleiding en interesses, en heeft er één of twee basisvakken met cijfer bij.
- Een student kiest nooit twee keer hetzelfde keuzevak.
- Er zijn 19 verschillende keuzevakken in de historie.
- Tevredenheid: 1: 1, 2: 56, 3: 735, 4: 1659, 5: 749.

### Patronen in de tijd

De historie bevat patronen over de tijd. Zoek die zelf met pandas, bijvoorbeeld met `pd.crosstab(h["gekozen_vak"], h["semester"])`:

- Sommige vakken worden in de loop van de tijd populairder, andere minder populair.
- Er komt een nieuw vak bij. Kijk wat er met dit vak en met de andere vakken gebeurt als het er is.
- Terugkerende studenten gedragen zich anders dan nieuwe studenten.
- Kijk ook of de tevredenheid verandert over de semesters.

**Opdracht voor jezelf:** beschrijf in je verslag welke patronen je vindt en hoe sterk ze zijn. Onderbouw dat met cijfers of een grafiek.

### Aanbevolen splitsing: train op 2025, test op 2026

Train op `2025-1` en `2025-2` en test op `2026-1` en `2026-2`. Een willekeurige split (`train_test_split`) laat het model keuzes uit de toekomst zien, waardoor de test te mooi uitvalt. In het echt adviseer je altijd studenten van **na** de periode waarop je getraind hebt. Een tijd-split meet dus eerlijker, en laat zien of je bot achterloopt als de wereld verandert.

### Het nieuwe vak: een vraag voor jullie

In de trainingsdata van 2025 bestaat "AI en ethiek" nog niet. Dat is bewust. Een nieuw vak komt in het echt ook zonder geschiedenis binnen.

- Wat doet jouw bot met een vak dat hij nooit gezien heeft?
- Hoeveel studenten in 2026 kiezen dit vak echt, en kan je bot ze dan nog goed adviseren?
- Hoe zou je dit oplossen? Denk aan de beschrijving van het vak, of een aparte regel voor nieuwe vakken.

Bespreek dit in je verslag, bij het onderdeel Eerlijkheid van de opdrachtpagina.

## Let op bij het modelleren

- Een student koos precies 1 vak. Het is geen lijst van meerdere goede vakken, dus een goed advies kan "fout" tellen als de student een ander passend vak koos. Daarom meet je met hit-rate@3 en niet met alleen de top 1.
- Lege cijfers in `studenten_breed.csv` betekenen "vak niet behaald", niet "cijfer 0". Onderzoek wat je het best kunt invullen, en wat dat doet met de afstand tussen studenten.
- Verschillende cijfer- en interessekolommen hebben verschillende schalen. Denk aan schalen (zie de opdrachtpagina) voordat je afstanden berekent.
- Voor de minst gekozen vakken is er weinig data, dus het advies is daar minder betrouwbaar. Dit geldt ook voor het aantal keuzes per vak per semester in de historie: wees voorzichtig met conclusies over kleine vakken.
- Populaire vakken worden vaker geadviseerd. Bespreek dit in je verslag (zie "Eerlijkheid" op de opdrachtpagina).
- In de historie staan studenten in meerdere semesters. Ze kunnen dus in train en test voorkomen. Dat is realistisch, maar maakt de test iets makkelijker voor die studenten.

## Laden met pandas

```python
import pandas as pd

studenten = pd.read_csv("studenten.csv")
breed = pd.read_csv("studenten_breed.csv")
vakken = pd.read_csv("keuzevakken.csv")

# vak_cijfers omzetten naar een dict per student
def lees_cijfers(tekst):
    return {v.split(":")[0]: float(v.split(":")[1]) for v in tekst.split(";")}

studenten["cijfers"] = studenten["vak_cijfers"].apply(lees_cijfers)
print(studenten.head())
print(studenten["gekozen_vak"].value_counts())

# historie en tijd-split
h = pd.read_csv("keuzes_historie.csv")
vakken26 = pd.read_csv("keuzevakken_2026.csv")   # 19 vakken

train = h[h["semester"].str.startswith("2025")]
test = h[h["semester"].str.startswith("2026")]

print(pd.crosstab(h["gekozen_vak"], h["semester"]))

# eerdere keuzes van een student
vorige = h.sort_values("semester").groupby("student_id")["gekozen_vak"].apply(list)
```
