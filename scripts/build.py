from __future__ import annotations

import argparse
import html
from itertools import groupby
import json
from pathlib import Path
import re
import shutil
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
TIME = re.compile(r"(\d{2}):([0-5]\d):([0-5]\d),(\d{3})")
CZECH_STATUS = {"demo": "Zkušební soubor", "published": "Vydáno", "draft": "Čeká na korekturu"}


def to_ms(stamp: str) -> int:
    match = TIME.fullmatch(stamp)
    if not match:
        raise ValueError(f"Neplatný čas SRT: {stamp}")
    hours, minutes, seconds, millis = map(int, match.groups())
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def validate_srt(path: Path) -> None:
    blocks = re.split(r"\n[ \t]*\n", path.read_text(encoding="utf-8-sig").strip())
    last_start = -1
    for number, block in enumerate(blocks, 1):
        index, timing, message = block.split("\n", 2)
        start, end = map(to_ms, timing.split(" --> "))
        if index != str(number) or not message.strip() or start < last_start or start >= end:
            raise ValueError(f"Neplatná položka SRT: {path.name}, pořadí {number}")
        last_start = start


def published_files(record: dict):
    title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", record["title"]).strip(" .")
    seen = set()
    for entry in record["episodes"]:
        season, episode = entry["season"], entry["episode"]
        if not title or type(season) is not int or type(episode) is not int or season < 0 or episode < 1 or (season, episode) in seen:
            raise ValueError(f"Neplatná nebo duplicitní epizoda: {record['id']}")
        seen.add((season, episode))
        name = f"{title} - S{season:02d}E{episode:02d}.cs.srt"
        yield entry, (ROOT / entry["file"] if "file" in entry else ROOT / "subtitles" / record["id"] / f"season-{season:02d}" / name)


def validate_catalog(records: list[dict], samples: Path) -> None:
    seen = set()
    for record in records:
        slug = record["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in seen:
            raise ValueError(f"Neplatné nebo duplicitní ID: {slug}")
        seen.add(slug)
        state = record["status"]
        if state not in CZECH_STATUS:
            raise ValueError(f"Neplatný stav náhledu: {state}")
        if state == "draft" and ("sample" in record or "episodes" in record):
            raise ValueError("Pracovní položka nesmí mít soubor ke stažení")
        if state == "published":
            if not record["episodes"]:
                raise ValueError("Vydaná položka nemá díly")
            for _, path in published_files(record):
                if path.suffix == ".vtt":
                    if not path.read_text(encoding="utf-8-sig").startswith("WEBVTT"):
                        raise ValueError(f"Neplatný VTT soubor: {path.name}")
                else:
                    validate_srt(path)
        if state == "demo":
            name = record["sample"]
            title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", record["title"]).strip(" .")
            episode = record["episode"]
            if not title or not re.fullmatch(r"S\d{2,}E\d{2,}", episode):
                raise ValueError(f"Neplatný název nebo číslo epizody: {slug}")
            if name != f"{title} - {episode}.cs.srt":
                raise ValueError(f"Neplatný název ukázky: {name}")
            validate_srt(samples / name)


def page(title: str, description: str, prefix: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="cs">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="description" content="{html.escape(description)}">
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" href="{prefix}style.css">
</head>
<body>
  <header><div class="shell nav">
    <a class="brand" href="{prefix}index.html"><span class="mark" aria-hidden="true">CZ</span> Czech Anime Subtitles</a>
    <a class="header-help" href="https://github.com/Tomatoucz/czech-anime-subtitles#jak-zapnout-titulky-ve-vlc-windows">Návod pro VLC</a>
  </div></header>
  <main class="shell">{body}</main>
  <footer><div class="shell"><a href="https://github.com/Tomatoucz/czech-anime-subtitles">O projektu na GitHubu</a></div></footer>
</body>
</html>
"""


def write_detail(output: Path, record: dict) -> None:
    title, description, slug = (
        html.escape(record[key]) for key in ("title", "description", "id")
    )
    aliases = html.escape(" · ".join(record["aliases"]))
    status = CZECH_STATUS[record["status"]]
    season = "—"
    display_episode = html.escape(record.get("episode", ""))
    release = html.escape(record.get("release", ""))
    if record["status"] == "demo":
        season_number, episode_number = re.fullmatch(r"S(\d{2,})E(\d{2,})", record["episode"]).groups()
        season, display_episode = int(season_number), int(episode_number)
        sample = record["sample"]
        link = f'<a class="button" href="../../downloads/{quote(sample)}" download>Stáhnout SRT</a>'
        note = f'Vlastní fiktivní text · verze {html.escape(record["version"])}'
    else:
        link = "Čeká na vydání"
        note = "Překlad s pomocí AI · časování vzorkově ověřeno"
    rows = f"<tr><td>{season}</td><td>{display_episode}</td><td>{link}</td></tr>"
    table = f'<table class="catalog-table episodes-table"><tbody>{rows}</tbody></table>'
    if record["status"] == "published":
        entries = sorted(published_files(record), key=lambda item: (item[0]["season"], item[0]["episode"]))
        sections = []
        for season, episodes in groupby(entries, key=lambda item: item[0]["season"]):
            rows = "".join(
                f'<tr><td>{html.escape(str(entry.get("label",entry["episode"])))}</td><td>'
                f'<a class="button" href="../../downloads/{quote(path.name)}" download>Stáhnout {path.suffix[1:].upper()}</a>'
                f'<span class="meta">{html.escape(entry["release"])}</span></td></tr>'
                for entry, path in episodes
            )
            sections.append(f"""<details>
  <summary>{"Série "+str(season) if season else "Speciály (S00)"}</summary>
  <table class="catalog-table episodes-table">
    <thead><tr><th scope="col">Díl anime</th><th scope="col">České titulky</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</details>""")
        table = "\n".join(sections)
    release_text = f"<p>Kompatibilní vydání: {release}</p>" if release else ""
    body = f"""<div class="detail">
  <nav aria-label="Drobečková navigace"><a href="../../index.html">Katalog</a> / {title}</nav>
  <h1>{title}</h1>
  <p class="meta">{aliases} · {int(record["year"])}</p>
  <p>{description}</p>
  <section class="card">
    <p class="meta">{status}</p>
    <h2>Díly</h2>
    {release_text}
    <p class="meta">{note}</p>
    {table}
  </section>
</div>"""
    folder = output / "anime" / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(
        page(f"{record['title']} – české titulky | Czech Anime Subtitles",
             record["description"], "../../", body), encoding="utf-8"
    )


def write_index(output: Path, records: list[dict]) -> None:
    rows = []
    for record in sorted(records, key=lambda row: row["title"].casefold()):
        route = f'anime/{record["id"]}/index.html'
        title = html.escape(record["title"])
        episode_codes = [
            f'S{entry["season"]:02d}E{entry["episode"]:02d}' for entry in record.get("episodes", [])
        ]
        searchable = html.escape(" ".join([record["title"], record.get("episode", ""), *episode_codes, *record["aliases"]]))
        state = record["status"]
        year = int(record["year"])
        progress = "100 % (1 z 1 dílu)" if state == "demo" else "Čeká na korekturu"
        if state == "published":
            count = len(record["episodes"])
            progress = f"{count} dostupných dílů"
        label = "Zkušební titul" if state == "demo" else str(year)
        rows.append(f"""<tr data-search="{searchable}" data-title="{title}" data-year="{year}" data-status="{state}">
  <th scope="row"><span class="anime-title">{title}</span><span class="meta">{label}</span></th>
  <td>{progress}</td>
  <td><a class="download-link" href="{route}" aria-label="Stáhnout titulky – {title}">Stáhnout titulky<span aria-hidden="true"> →</span></a></td>
</tr>""")
    years = "".join(f'<option value="{year}">{year}</option>' for year in sorted({int(record["year"]) for record in records}, reverse=True))
    states = "".join(f'<option value="{state}">{label}</option>' for state, label in CZECH_STATUS.items() if any(record["status"] == state for record in records))
    body = f"""<section class="hero" aria-labelledby="hero-title">
  <h1 id="hero-title">České titulky<br>k anime</h1>
  <p>Vyhledej anime, otevři jeho seznam dílů a stáhni titulky k epizodě, kterou sleduješ.</p>
  <label class="hero-search">Vyhledat anime nebo díl
    <span class="search-field"><input id="search" type="search" placeholder="Název anime nebo číslo epizody" aria-controls="title-table"></span>
  </label>
</section>
<section aria-labelledby="catalog">
  <div class="catalog-heading">
    <h2 id="catalog">Anime A–Z</h2>
    <div class="filters">
      <label>Rok<select id="year"><option value="">Všechny roky</option>{years}</select></label>
      <label>Stav<select id="status"><option value="">Všechny stavy</option>{states}</select></label>
    </div>
  </div>
  <p id="empty" role="status" hidden>Žádný titul neodpovídá hledání.</p>
  <table id="title-table" class="catalog-table">
    <thead><tr><th scope="col">Název anime</th><th scope="col">Přeloženo</th><th scope="col">Stáhnout titulky</th></tr></thead>
    <tbody>{"".join(rows)}</tbody>
  </table>
</section><script src="filter.js" defer></script>"""
    (output / "index.html").write_text(
        page("České titulky k anime | Czech Anime Subtitles",
             "Náhled katalogu českých titulků podle anime, epizod a vydání videa.", "", body),
        encoding="utf-8"
    )


def build(records: list[dict], output: Path, samples: Path = ROOT / "samples") -> None:
    validate_catalog(records, samples)
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError(f"Výstupní složka musí být prázdná: {output}")
    for asset in ("style.css", "filter.js"):
        shutil.copyfile(ROOT / "site" / asset, output / asset)
    downloads = output / "downloads"
    downloads.mkdir()
    for record in records:
        write_detail(output, record)
        if record["status"] == "published":
            for _, path in published_files(record):
                destination = downloads / path.name
                if destination.exists():
                    raise ValueError(f"Duplicitní název ke stažení: {path.name}")
                shutil.copyfile(path, destination)
        if record["status"] == "demo":
            name = record["sample"]
            shutil.copyfile(samples / name, downloads / name)
    write_index(output, records)
    (output / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Vytvoří místní neindexovaný náhled.")
    parser.add_argument("--output", type=Path, default=ROOT / "preview")
    parser.add_argument("--drafts", type=Path, help="Volitelná místní metadata bez souborů ke stažení.")
    args = parser.parse_args()
    records = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8-sig"))
    if args.drafts:
        drafts = json.loads(args.drafts.read_text(encoding="utf-8-sig"))
        if any(record.get("status") != "draft" for record in drafts):
            parser.error("--drafts přijímá pouze pracovní záznamy")
        records.extend(drafts)
    build(records, args.output)
    print(args.output / "index.html")


if __name__ == "__main__":
    main()
