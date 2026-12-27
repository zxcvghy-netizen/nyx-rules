#!/usr/bin/env python3
"""
Auto-builds exit-unlock.txt for Nyx SplitRouter from upstream MetaCubeX/meta-rules-dat
geosite lists + custom_include.txt - custom_exclude.txt.
"""
import datetime
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_URL = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/{name}.list"

UPSTREAM_LISTS = [
    # AI & Coding
    "openai",
    "anthropic",
    "google-gemini",
    "perplexity",
    "xai",
    "cursor",
    "bing",
    # Google (YouTube/googlevideo/dl.google.com/edgedl are filtered via custom_exclude.txt)
    "google",
    # Streaming & ACG
    "netflix",
    "disney",
    "spotify",
    "tiktok",
    "twitter",
    "discord",
    "reddit",
    "instagram",
    "threads",
    "crunchyroll",
    "niconico",
    "pixiv",
    "hulu",
    "hbo",
    "primevideo",
    "bahamut",
    "abema",
    "dmm",
    # Auth & Payments
    "paypal",
    "stripe",
]


def load_lines(path: pathlib.Path) -> list[str]:
    if not path.exists():
        return []
    out = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line.lower())
    return out


def fetch_geosite(name: str) -> list[str]:
    url = BASE_URL.format(name=name)
    req = urllib.request.Request(url, headers={"User-Agent": "nyx-rules-auto/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            text = resp.read().decode("utf-8", errors="ignore")
    except Exception as exc:
        print(f"[WARN] failed to fetch {name}: {exc}")
        return []

    items = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("DOMAIN-SUFFIX,"):
            line = line.split(",", 1)[1].strip()
        elif line.startswith("DOMAIN,"):
            line = "full:" + line.split(",", 1)[1].strip()
        elif line.startswith("DOMAIN-KEYWORD,"):
            line = "keyword:" + line.split(",", 1)[1].strip()
        elif line.startswith("+."):
            line = line[2:]
        elif line.startswith("."):
            line = line[1:]
        elif line.startswith("regexp:") or line.startswith("REGEXP,"):
            continue
        line = line.strip().lower()
        if line:
            items.append(line)
    print(f"[OK] {name}: {len(items)} rules")
    return items


def is_excluded(rule: str, excludes: set[str]) -> bool:
    if rule in excludes:
        return True
    if rule.startswith(("cidr:", "keyword:")):
        return False
    dom = rule[5:] if rule.startswith("full:") else rule
    for ex in excludes:
        if dom == ex or dom.endswith("." + ex):
            return True
    return False


def main() -> None:
    excludes = set(load_lines(ROOT / "custom_exclude.txt"))
    includes = load_lines(ROOT / "custom_include.txt")

    rules: set[str] = set()
    for name in UPSTREAM_LISTS:
        for r in fetch_geosite(name):
            if not is_excluded(r, excludes):
                rules.add(r)

    for r in includes:
        if not is_excluded(r, excludes):
            rules.add(r)

    sorted_rules = sorted(rules, key=lambda x: (x.startswith("cidr:"), x))
    if len(sorted_rules) < 200:
        print(f"[ABORT] Only {len(sorted_rules)} rules generated (<200); refusing to overwrite exit-unlock.txt")
        sys.exit(1)

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    header = [
        f"# Nyx Auto-Updated Split-Routing Rules ({len(sorted_rules)} entries)",
        f"# Updated: {now}",
        "# Source: MetaCubeX/meta-rules-dat + custom_include.txt - custom_exclude.txt",
        "",
    ]
    out_path = ROOT / "exit-unlock.txt"
    out_path.write_text("\n".join(header + sorted_rules) + "\n", encoding="utf-8")
    print(f"[DONE] Wrote {len(sorted_rules)} rules to {out_path}")


if __name__ == "__main__":
    main()
