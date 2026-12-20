# Návrh repozitáře a katalogu

**Doporučený název:** Czech Anime Subtitles. Repo `tomatoueu/czech-anime-subtitles`. „Anime titulky CZ“ doporučuji jako český podtitulek nebo vyhledávací frázi. „AnimeSRT.cz“ bych odložila, protože značka zbytečně omezuje budoucí ASS/VTT a předpokládá vlastní doménu.

## Rozdělení práce

| Část | Úloha |
| --- | --- |
| GitHub | Verze schválených souborů, změny, hlášení chyb a Releases |
| GitHub Pages | České stránky katalogu vytvořené z metadat |
| SubDL | Druhá cesta k titulkům s vlastní moderací a stavem |
| Lokální práce | Přepisy, audio, pracovní překlady, interní poznámky a doklady o oprávněních |

```text
.github/ISSUE_TEMPLATE/    Hlášení chyb a žádosti
catalog.json               Metadata lokálního vzorku
samples/                   Vlastní syntetický SRT k vyzkoušení
site/                      Styly a vyhledávání
scripts/                   Sestavení a validace
tests/                     Kontroly vzorku a odmítnutí chyb
docs/                      Publikační návrh a postup SubDL
subtitles/                 Budoucí schválené soubory podle anime a sezóny
```

Navržené Topics: `anime`, `czech-subtitles`, `anime-subtitles`, `cz-titulky`, `srt`, `ass`, `fansub`. Před prvním vydáním nastavit vlastní kontaktní cestu pro odstranění obsahu, oddělit licenci kódu od titulků a zavést revizi změn na hlavní větvi. GitHub Actions nejdřív provádí kontrolu s oprávněním ke čtení. Budoucí Pages nasazení spouštět ručně z hlavní větve pro potvrzenou revizi. Vydání značit samostatně pro každý titul a sezónu. Přidání dalších překladů vyžaduje doložit oprávnění a konkrétní kontrolu.

## Katalog a dohledatelnost

Domovská stránka nabídne vyhledávání podle variant názvu a filtry podle ročníku a stavu. Detail anime sdruží sezóny, epizody a kompatibilní střihy. U souboru zobrazit velikost a formát, verzi, stav korektury a použití AI. Úplný ZIP nabídnout teprve při doložené úplnosti sezóny.

UnderKotatsuSubs nabízí novinky a sezónní přehledy. Konoha u Naruta uvádí konkrétní kompatibilní vydání. SubDL vede samostatný katalog po sezónách a jazycích. Tento návrh staví na rychlé orientaci podle epizody a vydání videa, včetně převodu mezi průběžným číslováním a číslem epizody v sezóně. [UnderKotatsuSubs](https://www.underkotatsusubs.cz/) · [Konoha](https://www.konoha.cz/stazeni-titulku) · [SubDL](https://subdl.com/cs/subtitle/sd1667417/the-100-girlfriends-who-really-really-really-really-really-love-you)

První cílové dotazy jsou „[název] české titulky“, „[název] S03E10 CZ titulky“ a „[název] 3. série české titulky“. Pro každý vydaný titul jedna stálá stránka se skutečnými dostupnými epizodami. Po schválení veřejné adresy doplnit kanonické URL, sitemap s pravdivým `lastmod`, RSS, Open Graph, strukturovaná data a ověření v Google Search Console a Bing Webmaster Tools. Indexaci kontrolovat až na publikovaných URL a vyhodnocovat zobrazení, kliknutí i nefunkční odkazy. [Google SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)

## Co je v prototypu

Statická HTML stránka s českým vyhledáváním, detaily a stažením vlastního SRT. Indexování náhledu je vypnuté. Vzorek je fiktivní a samostatný od pracovních překladů. Živé Pages, Releases a SubDL následují až v samostatné schválené etapě. [GitHub Pages](https://docs.github.com/en/pages)
