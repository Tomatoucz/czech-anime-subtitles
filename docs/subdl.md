# Postup pro SubDL

SubDL má oddělený stav od GitHub Releases. Při chybě odeslání zachovej GitHub vydání i místní doklady. [Oficiální Upload API](https://subdl.com/api-doc/upload)

| Fáze | Co udělat |
| --- | --- |
| Příprava | Potvrdit oprávnění, přesnou kompatibilitu a korekturu. Zkontrolovat SRT/ASS, jazyk, ověřený identifikátor seriálu, sezónu, rozsah epizod, FPS a pořadí souborů. |
| Kontrola duplicity | Použít stabilní identitu seriál/sezóna/epizoda/vydání a SHA-256 souboru. Vyhledat existující odeslání v místní evidenci. |
| Rezervace | Po schválení odeslání získat `n_id` přes `GET /user/getNId` a zapsat jej mimo veřejný repozitář. |
| Soubor | Odeslat titulky přes `POST /user/uploadSingleSubtitle`, zachovat `file_n_id` každého souboru. |
| Metadata | Dokončit `POST /user/uploadSubtitle`. U strojového překladu použít `production_type=3`. Český kód ověřit v seznamu SubDL před skutečným odesláním. |
| Moderace | Po předání evidovat `pending`. Pomocí `GET /user/uploads/{n_id}` ověřovat `published` nebo `rejected` a uložit důvod. V katalogu přidat SubDL odkaz až po ověření veřejné stránky. |

Při přerušení navázat podle uložených identifikátorů. Při nejasném výsledku nejprve ověřit stav existujícího odeslání. Zamítnutou verzi nejdřív opravit. Token načíst při autorizované práci ze správce přihlašovacích údajů nebo z prostředí. Pro ruční předání stačí schválené SRT a doprovodná metadata. Pro skutečné napojení je potřeba ověřit přihlášení do SubDL a jazykový kód v jeho oficiálním seznamu.
