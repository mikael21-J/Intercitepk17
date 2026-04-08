import argparse
import json
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db.sqlite3"
MEDIA_DIR = BASE_DIR / "media" / "players"

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
COMMONS_FILE_URL = "https://commons.wikimedia.org/wiki/Special:FilePath/"
PLACEHOLDER_URL = "https://commons.wikimedia.org/wiki/Special:FilePath/No-image.png?width=512"

# Normalise a few misspelled names stored in the database.
ALIASES = {
    "Lionnel Messi": "Lionel Messi",
    "Tony Kross": "Toni Kroos",
    "Edimson Cavani": "Edinson Cavani",
    "Ronaldhino": "Ronaldinho",
    "Edin Nzeko": "Edin Dzeko",
    "Gorgio Chellini": "Giorgio Chiellini",
    "Mbeumo Yann": "Bryan Mbeumo",
    "Opamekano": "Dayot Upamecano",
    "Cristiano Ronaldo": "Cristiano Ronaldo",
    "Zlatan Ibrahimovic": "Zlatan Ibrahimovic",
    "Di Maria": "Angel Di Maria",
    "Barcola": "Bradley Barcola",
    "Pepe": "Pepe",
    "Cancelo": "Joao Cancelo",
    "Khedira": "Sami Khedira",
    "Gerard Pique": "Gerard Pique",
    "Carvajal": "Dani Carvajal",
    "Gundogan": "Ilkay Gundogan",
    "Luka Modric": "Luka Modric",
    "Neymar Jr": "Neymar",
    "André Onana": "Andre Onana",
    "Ruben Dias": "Ruben Dias",
    "Vinicius Junior": "Vinicius Junior",
    "Julian Alvarez": "Julian Alvarez",
    "Aurelien Tchouameni": "Aurelien Tchouameni",
    "Lionel Messi": "Lionel Messi",
}


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    normalized = re.sub(r"[^A-Za-z0-9._-]+", "_", normalized).strip("._")
    return normalized or "player"


def build_candidates(name: str) -> list[str]:
    base = ALIASES.get(name, name)
    variants = [base]

    if " Jr" in base:
        variants.append(base.replace(" Jr", ""))
    if "." in base:
        variants.append(base.replace(".", ""))
    if "-" in base:
        variants.append(base.replace("-", " "))

    cleaned = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode("ascii")
    if cleaned != base:
        variants.append(cleaned)

    seen = set()
    ordered = []
    for item in variants:
        item = item.strip()
        if item and item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def fetch_json(url: str, params: dict) -> dict:
    full_url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        full_url,
        headers={
            "User-Agent": "IntercitePK17Bot/1.0 (player photo updater)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def wikipedia_image_url(title: str) -> str | None:
    data = fetch_json(
        WIKIPEDIA_API,
        {
            "action": "query",
            "format": "json",
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": 600,
            "redirects": 1,
            "titles": title,
        },
    )
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        thumbnail = page.get("thumbnail")
        if thumbnail and thumbnail.get("source"):
            return thumbnail["source"]
    return None


def commons_image_url(title: str) -> str | None:
    data = fetch_json(
        WIKIPEDIA_API,
        {
            "action": "query",
            "format": "json",
            "prop": "pageprops",
            "redirects": 1,
            "titles": title,
        },
    )
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        page_image = page.get("pageprops", {}).get("page_image")
        if page_image:
            return COMMONS_FILE_URL + urllib.parse.quote(page_image)
    return None


def resolve_image_url(player_name: str) -> tuple[str, str]:
    for candidate in build_candidates(player_name):
        for resolver in (wikipedia_image_url, commons_image_url):
            try:
                url = resolver(candidate)
                if url:
                    return candidate, url
            except Exception:
                continue
        time.sleep(0.1)
    return "placeholder", PLACEHOLDER_URL


def download_file(url: str, destination: Path) -> None:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "IntercitePK17Bot/1.0 (player photo updater)"},
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        content_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
        data = response.read()

    if destination.suffix.lower() == ".jpg" and content_type == "image/png":
        destination = destination.with_suffix(".png")
    destination.write_bytes(data)


def with_retries(func, *args, retries: int = 4, base_sleep: float = 3.0):
    last_exc = None
    for attempt in range(retries):
        try:
            return func(*args)
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code != 429 or attempt == retries - 1:
                raise
        except Exception as exc:
            last_exc = exc
            if attempt == retries - 1:
                raise
        time.sleep(base_sleep * (attempt + 1))
    raise last_exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--team", help="Update only one team name")
    parser.add_argument(
        "--only-generic",
        action="store_true",
        help="Only retry players currently using the generic placeholder",
    )
    parser.add_argument(
        "--player-ids",
        nargs="*",
        type=int,
        default=[],
        help="Restrict to a list of player ids",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    query = """
        SELECT p.id, p.full_name
        FROM core_player p
        JOIN core_team t ON p.team_id = t.id
        WHERE 1 = 1
    """
    params = []
    if args.team:
        query += " AND t.name = ?"
        params.append(args.team)
    if args.only_generic:
        query += " AND p.photo = 'players/generic_player_placeholder.png'"
    if args.player_ids:
        placeholders = ",".join("?" for _ in args.player_ids)
        query += f" AND p.id IN ({placeholders})"
        params.extend(args.player_ids)
    query += " ORDER BY p.id"

    players = cur.execute(query, params).fetchall()

    updated = 0
    used_placeholder = 0
    failed = []

    for player_id, full_name in players:
        source_name, image_url = resolve_image_url(full_name)
        suffix = ".png" if "png" in image_url.lower() else ".jpg"
        filename = f"{player_id}_{slugify(full_name)}{suffix}"
        relative_path = Path("players") / filename
        destination = BASE_DIR / "media" / relative_path

        try:
            with_retries(download_file, image_url, destination)
            if not destination.exists() and destination.with_suffix(".png").exists():
                destination = destination.with_suffix(".png")
                relative_path = Path("players") / destination.name

            cur.execute(
                "UPDATE core_player SET photo = ? WHERE id = ?",
                (relative_path.as_posix(), player_id),
            )
            conn.commit()
            updated += 1
            if source_name == "placeholder":
                used_placeholder += 1
            print(f"[ok] {player_id} {full_name} <- {source_name}")
        except Exception as exc:
            failed.append((player_id, full_name, str(exc)))
            print(f"[fail] {player_id} {full_name}: {exc}", file=sys.stderr)

        time.sleep(1.5)

    print(
        json.dumps(
            {
                "updated": updated,
                "used_placeholder": used_placeholder,
                "failed": failed,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
