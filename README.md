# KPS — installations- og publiceringsvejledning

Denne mappe er hele hjemmesiden. Du behøver ikke kunne programmere.
Hjemmesiden bruger Jekyll på GitHub Pages. GitHub Actions bygger arkivet,
RSS-feedet, en A4-PDF pr. artikel, et samlet kompendium og en ZIP-fil med
alle individuelle PDF'er. Der er intet særskilt login eller CMS at betale for.

## 1. Første gang: læg hjemmesiden på GitHub

1. Download og pak ZIP-filen ud i Finder (Mac) eller Stifinder (Windows).
2. Opret en gratis konto på https://github.com, og bekræft din mail.
   Aktivér gerne totrinslogin.
3. Valgfrit: Opret en gratis organisation for KPS på https://github.com/organizations/plan.
   Så kan flere medlemmer administrere projektet senere. Du kan også bare bruge din egen konto.
4. Installér den gratis app GitHub Desktop fra https://desktop.github.com og log ind.
5. Vælg **File → New repository**. Navngiv den fx `kps`. Vælg en lokal mappe
   til projektet. Opret repository; behold standardindstillingerne.
6. Vælg **Repository → Show in Finder/Explorer**. Kopiér INDHOLDET af den
   udpakkede KPS-mappe ind i denne mappe. Overskriv eventuelt eksisterende
   README. Kopiér også den skjulte mappe `.github` og filen `.gitignore`.
   På Mac viser Cmd+Shift+. skjulte filer; på Windows vælg Vis → Skjulte elementer.
   Kopiér ikke en ydre KPS-mappe ind i repositoryet; index.html skal ligge i roden.
   Slet eller overskriv aldrig den skjulte `.git`-mappe, som GitHub Desktop opretter.
7. I GitHub Desktop: kontrollér at filerne ses under Changes. Skriv
   `Første version af KPS` i Summary og vælg **Commit to main**.
8. Vælg **Publish repository**. Fjern fluebenet ved *Keep this code private*
   og vælg evt. organisationen som ejer. Gratis Pages forudsætter her et offentligt repo.
9. På github.com: åbn repositoryet. Kontrollér at du ser `index.html`,
   `_posts`, `assets` og `.github/workflows/pages.yml` i roden, ikke inde i en ekstra mappe.
   Kontrollér under grenmenuen, at den primære gren hedder `main`.

## 2. Aktivér den gratis hjemmeside

1. På repositoryets webside: **Settings → Pages**.
2. Ved *Build and deployment*, vælg **GitHub Actions** som *Source*.
   Brug ikke *Deploy from a branch*; vores workflow laver PDF'er før publicering.
3. Gå til **Actions**. Vælg *Publicér KPS og generér PDF* og tryk **Run workflow**
   → main → **Run workflow**. Hvis Actions er slået fra, aktivér det under
   Settings → Actions → General (eller bed organisationens ejer om hjælp).
4. Vent på at både build og deploy bliver grønne. Første gang kan installation
   af Jekyll og Chromium tage flere minutter.
5. Under Settings → Pages finder du adressen, normalt
   `https://DIT-NAVN.github.io/kps/` eller organisationens tilsvarende adresse.
   Åbn den, prøv begge eksempeltekster, PDF-linket og kompendiet.
6. Før du annoncerer sitet: Erstat prøvetekster og den foreløbige om-side.
   Eksempelteksterne er bevidst synlige og markeret som prøver. Hvis du sletter
   begge, får du et tomt arkiv, indtil du tilføjer din første artikel.

Hvis noget bliver rødt under Actions, åbner du den seneste kørsel, klikker
på det røde trin, kopierer fejlteksten og sender den til mig. GitHub
beholder normalt den seneste vellykkede version online, hvis et nyt build fejler.

## 3. Tilslut dit eget domæne

Du kan vente med dette, indtil den gratis github.io-adresse virker.
Eksemplet nedenfor bruger psykogeografi.dk — skift til dit købte domæne.
Køb og ej domænet gennem din egen konto.

1. Verificér domænet i din GitHub-profil (Settings → Pages → Add a domain)
   eller organisationens Settings → Pages. GitHub viser en DNS TXT-post.
   Tilføj netop den TXT-post i din domæneudbyders DNS-panel, og tryk Verify.
   Behold TXT-posten efter verifikation.
2. Tilføj det købte domæne i repositoryets **Settings → Pages → Custom domain**.
3. Opret hos din domæneudbyder fire A-poster for roddomænet
   (navn/vært ofte @ eller blank):

   | Type | Navn | Værdi |
   | --- | --- | --- |
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | CNAME | www | DIT-NAVN.github.io |

   Erstat DIT-NAVN med dit faktiske GitHub-brugernavn eller organisationsnavn.
   Brug ikke https:// eller /kps i DNS. Fjern kun konkurrerende webposter
   for @ og www, hvis nødvendigt. Slet ikke mailposter (MX/TXT).
   Brug ikke wildcard DNS. Ved tvivl spørg domæneudbyderens support.
4. Vent på DNS-kontrollen i GitHub (kan tage op til 24 timer) og aktivér
   **Enforce HTTPS**, så snart den er tilgængelig.
5. Kør workflow igen under Actions, så RSS og PDF-links bruger den nye adresse.

Vores workflow henter domænet fra GitHub Pages automatisk. Du skal ikke
ændre `_config.yml` eller oprette en CNAME-fil manuelt.

## 4. Publicér din første artikel — uden GitHub Desktop

1. Log på github.com → åbn KPS-repositoryet → klik på mappen `_posts`.
2. Klik **Add file → Create new file**.
3. Giv filen et navn med dato og en simpel titel, fx
   `2027-01-15-om-byens-gader.md`. Brug din faktiske publiceringsdato.
   Filnavnet skal starte med YYYY-MM-DD og slutte med .md. Undgå æ, ø, å,
   mellemrum og specialtegn i filnavnet; titlen i teksten kan indeholde dem.
4. Indsæt denne tekst, og erstat værdierne og brødteksten:

       ---
       title: "Om byens gader"
       author: "Dit navn"
       lang: da
       number: "001"
       ---
       Her skriver jeg min artikel.

       ## En mellemrubrik

       Her fortsætter teksten.

   De to linjer med tre bindestreger skal bevares. Det er metadata, der ikke
   vises som rå kode. Brug `lang: en` til engelske tekster. Nummer er valgfrit:
   slet linjen hvis du ikke ønsker nummerering. Undgå fremtidige datoer, da
   Jekyll normalt skjuler fremtidige artikler.
5. Klik **Commit changes** (vælg main, hvis du bliver spurgt).
6. Vent på den grønne kørsel i Actions. Artiklen dukker automatisk op på
   forsiden, det respektive sprogarkiv og RSS. Alle PDF'er bliver opdateret.

### Formatering

- Tom linje mellem afsnit.
- `## Mellemrubrik` giver en overskrift.
- `*kursiv*` og `**fed**`.
- `[Tekst til link](https://eksempel.dk)` giver et link.
- Fodnoter: skriv `En påstand.[^1]` og senere `[^1]: Min kilde.`.
- Du kan skrive i Word først, men kopier selve teksten, ikke Word-filen.

### Billeder og dokumenter

1. Åbn `assets/images` → **Add file → Upload files**. Upload fx `kort.jpg`.
2. Føj denne linje til artiklen:

       ![Beskrivelse af kortet]({{ '/assets/images/kort.jpg' | relative_url }})

3. Tilføj en kreditering på en separat linje, fx `*Kort: Samling / fotograf.*`.
   Brug materiale du har ret til at offentliggøre. Brug helst små billeder;
   GitHubs browser-upload har en grænse på 25 MiB pr. fil.
4. Du kan også uploade en eksisterende PDF i en mappe du opretter under
   `assets`, fx `assets/dokumenter/`, og linke til den:

       [Download dokument]({{ '/assets/dokumenter/dokument.pdf' | relative_url }})

   Den eksterne PDF bliver ikke flettet ind i det genererede kompendium;
   kun artiklens HTML (tekst, billeder, links) indgår.

### Redigér eller fjern en artikel

Klik på filen i _posts → blyant (Edit this file), ret teksten → Commit changes.
Du kan slette eksempler via filens menu → Delete file → Commit changes.
Slet kun den relevante artikel, og vent på en ny grøn kørsel.
Ændring af titel bevarer normalt artiklens adresse; omdøbning af filen ændrer den.

Alt i det offentlige repository er synligt, også historikken.
Lad derfor kladder, private oplysninger og upublicerede billeder blive på din computer.
At slette en fil fjerner den fra den byggede side, men ikke nødvendigvis fra Git-historikken.

## 5. Hvad der sker automatisk

- Jekyll læser alle daterede Markdown-filer i _posts og opbygger HTML-sider.
- Forsiden viser de seneste ti, arkivet viser alle opdelt efter sprog.
- RSS-feedet opdateres på /feed.xml.
- Hver artikel får en PDF (A4, klassisk bogtypografi, sidetal), genereret fra HTML.
- Kompendiet indeholder alle artikler i kronologisk rækkefølge med indholdsfortegnelse.
- ZIP-download indeholder alle individuelle artikel-PDF'er.
- Nye PDF'er laves ved hver succesfuld workflow-kørsel. Du skal ikke uploade dem.

PDF'erne viser brødtekst og billeder, ikke hjemmesidens navigation.
Det medfølgende logo er dit originale upload, placeret uden redigering på forsiden og kompendiet.
Store billeder og meget lange tabeller kan kræve redaktionel tilpasning ved print.
RSS omfatter de seneste 30 artikler.

## 6. Hvilke filer er vigtige?

| Fil/mappe | Funktion |
| --- | --- |
| _posts/ | Alle artikler |
| assets/images/ | Logo og billeder |
| om.html | Foreløbig dansk/engelsk præsentation |
| index.html | Forside |
| assets/style.css | Typografi og PDF-layout |
| .github/workflows/pages.yml | Automatisk udgivelse |
| scripts/generate_pdfs.py | PDF- og ZIP-produktion |
| ARTIKEL-SKABELON.md | Kopiér teksten herfra til næste artikel |

## 7. Officielle vejledninger

- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Eget domæne: https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
- Domæneverifikation: https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages
- Upload af filer: https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository
- Jekyll: https://jekyllrb.com/docs/posts/

Normal drift for et lille offentligt, ikke-kommercielt tekstarkiv kan ske
inden for GitHubs gratisvilkår; domænet betales separat. Overvåg plads og
byggetid, især hvis arkivet med årene får mange hundredvis af PDF'er.

## Teknisk lokal test (valgfri, ikke nødvendigt for publicering)

Med Ruby 3.3, Bundler, Python 3.12:

    bundle install
    bundle exec jekyll build
    pip install -r requirements.txt
    python -m playwright install chromium
    python scripts/generate_pdfs.py _site
    python -m http.server 8000 --directory _site

Åbn http://localhost:8000. Brug en rigtig webserver frem for dobbeltklik på
Jekylls kilde-HTML, da Liquid-koden skal bygges først.
