#!/usr/bin/env python3
"""Select a Site Wise daily research target."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from string import Template


ROOT = Path(__file__).resolve().parents[1]
TOP_SITE_PATH = ROOT / "top_site.jsonl"
TEMPLATE_PATH = ROOT / "reports" / "template.html"
REPORTS_DIR = ROOT / "reports"
AGGREGATED_HOSTS = {
    "blog.naver.com": {
        "match_hosts": ("m.blog.naver.com",),
        "match_suffixes": (),
        "note": "Mobile Naver Blog host (m.blog.naver.com) serves the same /{blogId}/{logNo} posts and is analyzed together as Naver Blog.",
    },
    "clevelandclinic.org": {
        "match_hosts": ("my.clevelandclinic.org",),
        "match_suffixes": (),
        "note": "The patient-facing content host (my.clevelandclinic.org) is analyzed together with the apex as Cleveland Clinic.",
    },
    "bookmyshow.com": {
        "match_hosts": ("in.bookmyshow.com",),
        "match_suffixes": (),
        "note": "The India locale host (in.bookmyshow.com) is analyzed together as BookMyShow.",
    },
    "facebook.com": {
        "match_hosts": ("m.facebook.com", "mbasic.facebook.com", "touch.facebook.com"),
        "match_suffixes": (),
        "note": "Mobile/basic/touch Facebook hosts are analyzed together as Facebook.",
    },
    "imdb.com": {
        "match_hosts": ("m.imdb.com",),
        "match_suffixes": (),
        "note": "Mobile IMDb hosts are analyzed together as IMDb.",
    },
    "youtube.com": {
        "match_hosts": ("m.youtube.com",),
        "match_suffixes": (),
        "note": "Mobile YouTube hosts are analyzed together as YouTube.",
    },
    "wikipedia.org": {
        "match_hosts": (),
        "match_suffixes": (".wikipedia.org",),
        "note": "Language editions are analyzed together as Wikipedia.",
    },
    "pornhub.com": {
        "match_hosts": (),
        "match_suffixes": (".pornhub.com",),
        "note": "Locale subdomains (es., it., etc.) are analyzed together as Pornhub.",
    },
    "xhamster.com": {
        "match_hosts": ("xhamster.desi", "amp.xhamster.com"),
        "match_suffixes": (),
        "note": "The xhamster.desi mirror serves the same video ID space and xhcdn.com assets, and amp.xhamster.com 302s to the apex, so they are analyzed together as xHamster.",
    },
    "yelp.com": {
        "match_hosts": ("m.yelp.com",),
        "match_suffixes": (),
        "note": "Mobile Yelp hosts are analyzed together as Yelp.",
    },
    "spotify.com": {
        "match_hosts": ("open.spotify.com",),
        "match_suffixes": (),
        "note": "The web player (open.spotify.com) and the marketing/account domain are analyzed together as Spotify.",
    },
    "whatsapp.com": {
        "match_hosts": ("web.whatsapp.com",),
        "match_suffixes": (),
        "note": "The web client (web.whatsapp.com) is analyzed together as WhatsApp.",
    },
    "steampowered.com": {
        "match_hosts": ("store.steampowered.com",),
        "match_suffixes": (),
        "note": "The storefront (store.steampowered.com) is analyzed together as Steam.",
    },
    "blocksite.co": {
        "match_hosts": ("user.blocksite.co",),
        "match_suffixes": (),
        "note": "The web dashboard (user.blocksite.co) is analyzed together with the marketing domain as BlockSite.",
    },
    "rakuten.co.jp": {
        "match_hosts": ("search.rakuten.co.jp",),
        "match_suffixes": (),
        "note": "Ichiba product search (search.rakuten.co.jp) is analyzed together with the mall as Rakuten.",
    },
    "telegram.org": {
        "match_hosts": ("web.telegram.org",),
        "match_suffixes": (),
        "note": "The web client (web.telegram.org) is analyzed together as Telegram.",
    },
    "chiebukuro.yahoo.co.jp": {
        "match_hosts": ("detail.chiebukuro.yahoo.co.jp",),
        "match_suffixes": (),
        "note": "Thread pages and sitemaps (detail.chiebukuro.yahoo.co.jp) are analyzed together with the top host as Yahoo!知恵袋.",
    },
    "cloud.microsoft": {
        "match_hosts": ("office.com",),
        "match_suffixes": (".cloud.microsoft",),
        "note": "Microsoft 365 app subdomains (word., excel., outlook., etc.) and office.com, which 301s to m365.cloud.microsoft, are analyzed together as cloud.microsoft.",
    },
    "eci.gov.in": {
        "match_hosts": (),
        "match_suffixes": (".eci.gov.in",),
        "note": "Service subdomains (results., voters., electoralsearch., affidavit., ecinet., etc.) are analyzed together as the Election Commission of India.",
    },
    "uptodown.com": {
        "match_hosts": (),
        "match_suffixes": (".uptodown.com",),
        "note": "Language hosts (en., br., id., etc.) and per-app subdomains ({app}.{lang}.uptodown.com) serve one catalogue and are analyzed together as Uptodown.",
    },
    "onlyfans.com": {
        "match_hosts": ("of.tv",),
        "match_suffixes": (".onlyfans.com",),
        "note": "Service subdomains (blog., store., start., etc.) and of.tv, the company's free video service, are analyzed together as OnlyFans.",
    },
    "vk.com": {
        "match_hosts": ("vk.ru", "m.vk.ru", "m.vk.com", "id.vk.ru", "id.vk.com"),
        "match_suffixes": (),
        "note": "vk.ru serves the same product and robots.txt as vk.com; the mobile and login hosts are analyzed together as VKontakte. VK Video (vkvideo.ru) stays a separate target.",
    },
    "gismeteo.ru": {
        "match_hosts": ("gismeteo.by", "gismeteo.kz"),
        "match_suffixes": (),
        "note": "The Belarus and Kazakhstan hosts reuse the same place IDs (hreflang alternates) and are analyzed together as Gismeteo.",
    },
    "softonic.com": {
        "match_hosts": ("en.softonic.com",),
        "match_suffixes": (),
        "note": "The English host (en.softonic.com) serves the same program catalogue and is covered by the softonic.com report; analyzed together as Softonic.",
    },
    "savefrom.net": {
        "match_hosts": ("en1.savefrom.net",),
        "match_suffixes": (),
        "note": "The apex 302s to en1.savefrom.net, which serves the tool pages; analyzed together as SaveFrom.",
    },
    "espncricinfo.com": {
        "match_hosts": ("cricinfo.com",),
        "match_suffixes": (),
        "note": "The legacy cricinfo.com apex 302s to www.cricinfo.com, which serves the espncricinfo edition cookies; analyzed together as ESPNcricinfo.",
    },
    "indiatimes.com": {
        "match_hosts": ("timesofindia.indiatimes.com",),
        "match_suffixes": (),
        "note": "The Times of India host (timesofindia.indiatimes.com) shares the Times Internet CMS msid space with the apex and is analyzed together as Indiatimes / Times of India.",
    },
}


def load_sites(path: Path) -> list[dict]:
    sites = []
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                sites.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
    return sites


def report_exists(host: str) -> bool:
    return any(REPORTS_DIR.glob(f"*/{host}.html"))


def canonical_host(host: str) -> str:
    for canonical, rule in AGGREGATED_HOSTS.items():
        if host == canonical:
            return canonical
        if host in rule.get("match_hosts", ()):
            return canonical
        if any(host.endswith(suffix) for suffix in rule["match_suffixes"]):
            return canonical
    return host


def aggregate_sites(sites: list[dict]) -> list[dict]:
    grouped: dict[str, dict] = {}

    for rank, site in enumerate(sites, start=1):
        host = site["host"]
        canonical = canonical_host(host)
        traffic = float(site.get("traffic_score") or 0)
        authority = float(site.get("authority_score") or 0)

        group = grouped.setdefault(
            canonical,
            {
                "host": canonical,
                "traffic_score": traffic,
                "authority_score": authority,
                "rank": rank,
                "members": [],
            },
        )
        group["rank"] = min(group["rank"], rank)
        group["traffic_score"] = max(float(group["traffic_score"]), traffic)
        group["authority_score"] = max(float(group["authority_score"]), authority)
        group["members"].append(site)

    aggregated = []
    for site in grouped.values():
        if len(site["members"]) > 1 or site["host"] in AGGREGATED_HOSTS:
            site["aggregated"] = True
            site["aggregation_note"] = AGGREGATED_HOSTS[site["host"]]["note"]
        else:
            site.pop("members")
        aggregated.append(site)

    return aggregated


def is_reported(site: dict) -> bool:
    if report_exists(site["host"]):
        return True
    return any(report_exists(member["host"]) for member in site.get("members", []))


def traffic_key(site: dict) -> tuple[float, int]:
    return (-float(site.get("traffic_score") or 0), int(site.get("rank") or 0))


def select_site(sites: list[dict], strategy: str) -> dict:
    candidates = [site for site in aggregate_sites(sites) if not is_reported(site)]
    if not candidates:
        raise ValueError("No unreported sites remain.")

    if strategy == "traffic":
        return sorted(candidates, key=traffic_key)[0]
    if strategy == "order":
        return candidates[0]

    raise ValueError(f"Unknown strategy: {strategy}")


def create_draft(site: dict, date: str) -> Path:
    template = Template(TEMPLATE_PATH.read_text(encoding="utf-8"))
    report_dir = REPORTS_DIR / date
    report_dir.mkdir(parents=True, exist_ok=True)

    path = report_dir / f"{site['host']}.html"
    if path.exists():
        raise FileExistsError(f"Report already exists: {path}")

    content = template.safe_substitute(
        host=site["host"],
        date=date,
        grouped_hosts=", ".join(member["host"] for member in site.get("members", [])),
    )
    path.write_text(content, encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strategy",
        choices=["traffic", "order"],
        default="traffic",
        help="How to choose the next site. Defaults to traffic.",
    )
    parser.add_argument(
        "--date",
        default=dt.date.today().isoformat(),
        help="Report date in YYYY-MM-DD format. Defaults to today.",
    )
    parser.add_argument(
        "--create-draft",
        action="store_true",
        help="Create reports/YYYY-MM-DD/host.html from the report template.",
    )
    args = parser.parse_args()

    sites = load_sites(TOP_SITE_PATH)
    site = select_site(sites, args.strategy)

    print(json.dumps(site, ensure_ascii=False))

    if args.create_draft:
        path = create_draft(site, args.date)
        print(path.relative_to(ROOT))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
