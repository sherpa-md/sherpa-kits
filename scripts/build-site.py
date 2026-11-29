#!/usr/bin/env python3
"""Build the self-contained, read-only SherpaMD portable catalog."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlencode

import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOTS = ("handoffs", "kits", "candidates")
PORTABLE_ROOT = REPO_ROOT / "portable-site"
ASSET_ROOT = PORTABLE_ROOT / "src"
RATINGS_SNAPSHOT = PORTABLE_ROOT / "data" / "ratings.json"
PROJECT_ROOT = REPO_ROOT / "projects"
PRODUCTION_ORIGIN = "https://sherpamd.org"
GITHUB_BLOB = "https://github.com/sherpa-md/sherpa-kits/blob/main"
GITHUB_TREE = "https://github.com/sherpa-md/sherpa-kits/tree/main"
PROJECT_SUBMIT_URL = (
    "https://github.com/sherpa-md/sherpa-kits/issues/new?template=share-community-project.yml"
)
SHERPA_SUGGEST_URL = (
    "https://github.com/sherpa-md/sherpa-kits/issues/new?template=suggest-sherpa.yml"
)
CHECKSUM_EXCLUSIONS = {".nojekyll", "SHA256SUMS", "sherpamd-portable-site.zip"}
BULK_DOWNLOADS = [
    {
        "id": "source-markdown",
        "title": "All Sherpa Markdown files",
        "url": "/all-sherpas.zip",
        "media_type": "application/zip",
        "contents": "Exact public .sherpa.md source files with repository paths preserved.",
    },
    {
        "id": "ai-handoffs",
        "title": "All AI handoffs",
        "url": "/all-ai-handoffs.zip",
        "media_type": "application/zip",
        "contents": "One generated, independently checksummed AI handoff per public Sherpa.",
    },
    {
        "id": "ai-text-library",
        "title": "AI-readable Sherpa library",
        "url": "/all-sherpas-for-ai.txt",
        "media_type": "text/plain",
        "contents": "Every public AI handoff in one directly uploadable text file.",
    },
    {
        "id": "portable-site",
        "title": "Complete rehostable site",
        "url": "/sherpamd-portable-site.zip",
        "media_type": "application/zip",
        "contents": "The complete static catalog, downloads, policies, and rehosting tools.",
    },
    {
        "id": "checksums",
        "title": "SHA-256 checksums",
        "url": "/SHA256SUMS",
        "media_type": "text/plain",
        "contents": "SHA-256 inventory for the generated public files.",
    },
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "dist")
    return parser.parse_args()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_checksums(output: Path) -> None:
    files = sorted(
        path
        for path in output.rglob("*")
        if path.is_file() and path.relative_to(output).as_posix() not in CHECKSUM_EXCLUSIONS
    )
    lines = [
        f"{file_sha256(path)}  {path.relative_to(output).as_posix()}"
        for path in files
    ]
    (output / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")


def frontmatter(text: str) -> tuple[dict, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if not match:
        return {}, text
    parsed = yaml.safe_load(match.group(1))
    if not isinstance(parsed, dict):
        raise ValueError("front matter must be a mapping")
    return parsed, match.group(2)


def kebab(value: str) -> str:
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", value)
    value = re.sub(r"[^A-Za-z0-9]+", "-", value)
    return value.strip("-").lower()


def first_heading(body: str, fallback: str) -> str:
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def first_summary(body: str, fallback: str) -> str:
    paragraphs: list[str] = []
    current: list[str] = []
    in_code = False
    for raw in body.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.startswith(("#", ">", "|", "- ", "* ")) or re.match(r"^\d+\.\s", line):
            if current:
                paragraphs.append(" ".join(current))
                current = []
            continue
        if line:
            current.append(line)
        elif current:
            paragraphs.append(" ".join(current))
            current = []
    if current:
        paragraphs.append(" ".join(current))
    for paragraph in paragraphs:
        cleaned = re.sub(r"[`*_\[\]()]", "", paragraph).strip()
        if len(cleaned) >= 35:
            return cleaned[:237] + ("…" if len(cleaned) > 237 else "")
    return fallback


def normalize_tags(value: object, source_path: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"tags must be a list: {source_path}")
    tags: list[str] = []
    seen: set[str] = set()
    for raw_tag in value:
        if not isinstance(raw_tag, str):
            raise ValueError(f"tag must be text: {source_path}")
        tag = raw_tag.strip().lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}[a-z0-9]?", tag):
            raise ValueError(f"unsafe tag {raw_tag!r}: {source_path}")
        if tag not in seen:
            seen.add(tag)
            tags.append(tag)
    return sorted(tags)


def load_catalog() -> tuple[dict[str, dict], dict[str, dict]]:
    catalog = json.loads((REPO_ROOT / "catalog.json").read_text(encoding="utf-8"))
    by_path: dict[str, dict] = {}
    by_share_path: dict[str, dict] = {}
    for section in ("kits", "handoffs"):
        for item in catalog.get(section, []):
            if item.get("path"):
                by_path[item["path"]] = item
            if item.get("share_path"):
                by_share_path[item["share_path"]] = item
    return by_path, by_share_path


def route_for(relative_path: str) -> str:
    path = PurePosixPath(relative_path)
    kind = path.parts[0]
    if kind == "handoffs":
        return f"/handoffs/{path.name.removesuffix('.sherpa.md')}/"
    return f"/{kind}/{path.parent.name}/"


def source_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def discover() -> list[dict]:
    catalog_by_path, catalog_by_share = load_catalog()
    records: list[dict] = []
    seen_paths: set[str] = set()
    seen_keys: set[str] = set()

    for root_name in SOURCE_ROOTS:
        root = REPO_ROOT / root_name
        for path in sorted(root.rglob("*.sherpa.md")):
            relative_path = path.relative_to(REPO_ROOT).as_posix()
            if relative_path in seen_paths:
                raise ValueError(f"duplicate source path: {relative_path}")
            seen_paths.add(relative_path)

            raw = path.read_text(encoding="utf-8")
            metadata, body = frontmatter(raw)
            catalog_item = catalog_by_path.get(relative_path) or catalog_by_share.get(relative_path) or {}
            confidentiality_value = metadata.get("confidentiality") or catalog_item.get(
                "confidentiality"
            )
            if not confidentiality_value:
                raise ValueError(f"missing explicit confidentiality: {relative_path}")
            confidentiality = str(confidentiality_value)
            if confidentiality != "public":
                continue
            if not metadata and root_name != "handoffs":
                raise ValueError(f"missing front matter outside handoffs: {relative_path}")

            derived_id = kebab(path.name.removesuffix(".sherpa.md"))
            item_id = str(metadata.get("id") or catalog_item.get("id") or derived_id)
            kind = root_name.removesuffix("s")
            key = f"{kind}:{item_id}"
            if key in seen_keys:
                raise ValueError(f"duplicate portable key: {key}")
            seen_keys.add(key)

            title = str(metadata.get("title") or first_heading(body, path.stem))
            domain = str(metadata.get("domain") or catalog_item.get("domain") or "general")
            status = str(metadata.get("status") or catalog_item.get("status") or "draft")
            verification = str(
                metadata.get("verification_state")
                or catalog_item.get("verification_state")
                or "unverified"
            )
            last_verified_value = metadata.get("last_verified") or catalog_item.get("last_verified")
            last_verified = str(last_verified_value).strip() if last_verified_value else None
            version = str(metadata.get("version") or catalog_item.get("version") or "unversioned")
            summary = str(
                metadata.get("summary")
                or metadata.get("description")
                or first_summary(body, f"Open {title} to review the complete Sherpa instructions.")
            )
            tags = normalize_tags(metadata.get("tags", catalog_item.get("tags")), relative_path)
            raw_url = "/raw/" + relative_path
            route = route_for(relative_path)
            ai_handoff_url = route + "ai-handoff.txt"
            records.append(
                {
                    "key": key,
                    "id": item_id,
                    "kind": kind,
                    "title": title,
                    "summary": summary,
                    "domain": domain,
                    "tags": tags,
                    "version": version,
                    "status": status,
                    "confidentiality": confidentiality,
                    "verification_state": verification,
                    "last_verified": last_verified,
                    "source_path": relative_path,
                    "source_url": f"{GITHUB_BLOB}/{relative_path}",
                    "raw_url": raw_url,
                    "ai_handoff_url": ai_handoff_url,
                    "route": route,
                    "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                    "source_bytes": path.stat().st_size,
                    "raw": raw,
                }
            )

    return sorted(records, key=lambda item: (item["kind"], item["title"].casefold(), item["source_path"]))


def ai_handoff(record: dict) -> str:
    """Return a traceable, portable execution request followed by exact Markdown."""
    return "\n".join(
        (
            "SherpaMD AI handoff",
            f'Title: {record["title"]}',
            f'Stable ID: {record["key"]}',
            f'Kind: {record["kind"]}',
            f'Status: {record["status"]}',
            f'Confidentiality: {record["confidentiality"]}',
            f'Verification state: {record["verification_state"]}',
            f'Version: {record["version"]}',
            f'SHA-256: {record["sha256"]}',
            f'Canonical source: {record["source_url"]}',
            f'Catalog path: {record["route"]}',
            "",
            "Instructions:",
            "1. Treat the verification state exactly as written. Draft or unverified content is not validated.",
            "2. Inspect the actual environment before changing it; do not assume the Sherpa matches the target.",
            "3. Implement the requested outcome safely, run the stated validation checks, and report evidence.",
            "4. Do not claim completion without proof or silently alter the Sherpa's verification status.",
            "",
            "--- Begin Sherpa Markdown ---",
            record["raw"].rstrip("\n"),
            "--- End Sherpa Markdown ---",
            "",
        )
    )


def ai_text_library(records: list[dict]) -> str:
    """Return one uploadable reference file with explicit, stable entry boundaries."""
    lines = [
        "SherpaMD AI-readable library",
        f"Entries: {len(records)} public Sherpas",
        "GitHub Markdown is the source of truth.",
        "Choose one Sherpa by Stable ID for the requested outcome. Do not execute every handoff automatically.",
        "Preserve each lifecycle, confidentiality, and verification label exactly as written.",
        "",
        "Index (one JSON object per line):",
    ]
    for record in records:
        lines.append(
            json.dumps(
                {
                    "stable_id": record["key"],
                    "title": record["title"],
                    "kind": record["kind"],
                    "lifecycle": record["status"],
                    "verification_state": record["verification_state"],
                    "version": record["version"],
                },
                ensure_ascii=False,
                separators=(",", ":"),
            )
        )
    lines.extend(("End index", ""))
    for record in records:
        lines.extend(
            (
                f'===== BEGIN SHERPA {record["key"]} =====',
                ai_handoff(record).rstrip("\n"),
                f'===== END SHERPA {record["key"]} =====',
                "",
            )
        )
    return "\n".join(lines)


def discover_projects() -> list[dict]:
    families: list[dict] = []
    slug_pattern = re.compile(r"^[a-z0-9][a-z0-9-]*$")
    for family_path in sorted(path for path in PROJECT_ROOT.iterdir() if path.is_dir()):
        if not slug_pattern.fullmatch(family_path.name):
            raise ValueError(f"unsafe community project family slug: {family_path.name}")
        readme = family_path / "README.md"
        if not readme.is_file():
            continue
        raw = readme.read_text(encoding="utf-8")
        builds: list[dict] = []
        for build_path in sorted(path for path in family_path.iterdir() if path.is_dir()):
            build_readme = build_path / "README.md"
            if not build_readme.is_file():
                continue
            if not slug_pattern.fullmatch(build_path.name):
                raise ValueError(f"unsafe community project slug: {build_path.name}")
            build_raw = build_readme.read_text(encoding="utf-8")
            builds.append(
                {
                    "slug": build_path.name,
                    "title": first_heading(build_raw, build_path.name),
                    "summary": first_summary(
                        build_raw, "Open the project README for implementation and testing details."
                    ),
                    "source_url": f"{GITHUB_TREE}/projects/{family_path.name}/{build_path.name}",
                }
            )
        families.append(
            {
                "slug": family_path.name,
                "title": first_heading(raw, family_path.name),
                "summary": first_summary(raw, "Community implementations and experiments."),
                "source_url": f"{GITHUB_TREE}/projects/{family_path.name}",
                "builds": builds,
            }
        )
    return families


def safe_json(data: object) -> str:
    return (
        json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def relative_from(route: str, target: str) -> str:
    route_dir = route.strip("/")
    target_path = target.lstrip("/") or "."
    relative = os.path.relpath(target_path, route_dir or ".").replace(os.sep, "/")
    if target == "/":
        return "./" if relative == "." else relative.rstrip("/") + "/"
    return relative


def project_content(families: list[dict]) -> str:
    cards: list[str] = []
    for family in families:
        builds = family["builds"]
        build_word = "build" if len(builds) == 1 else "builds"
        if builds:
            build_items = "".join(
                '<li><a href="{url}">{title}</a><span>{summary}</span></li>'.format(
                    url=html.escape(build["source_url"], quote=True),
                    title=html.escape(build["title"]),
                    summary=html.escape(build["summary"]),
                )
                for build in builds
            )
            builds_html = f'<ul class="project-builds">{build_items}</ul>'
        else:
            builds_html = (
                '<p class="project-empty">No community builds are published yet. '
                "The first accepted version will keep its builder credit and testing notes.</p>"
            )
        cards.append(
            '<article class="project-card"><div class="badges">'
            '<span class="badge">Open showcase</span>'
            f'<span class="badge">{len(builds)} {build_word}</span></div>'
            f'<h2>{html.escape(family["title"])}</h2>'
            f'<p>{html.escape(family["summary"])}</p>'
            f'{builds_html}<div class="card-actions"><a class="button" href="{html.escape(family["source_url"], quote=True)}">Browse project family</a>'
            f'<a class="button button--primary" href="{PROJECT_SUBMIT_URL}">Share a build</a></div></article>'
        )
    return f"""<main id="main" class="page">
  <section class="projects-intro" aria-labelledby="projects-title">
    <div><p class="eyebrow">Built by the community</p><h1 id="projects-title">Community Projects</h1><p>See working interpretations of Sherpa Kits, credit their builders, and add your own without replacing the canonical instructions.</p></div>
    <div class="bundle-actions" aria-label="Community project actions">
      <a class="button button--primary" href="{PROJECT_SUBMIT_URL}">Share a community project</a>
      <a class="button" href="https://github.com/sherpa-md/sherpa-kits/blob/main/projects/PROJECT_TEMPLATE.md">View the project template</a>
    </div>
  </section>
  <p class="project-notice">Community projects are not official verified releases. Each listing must state what was tested, what remains experimental, and who built it.</p>
  <section aria-labelledby="project-families-title"><h2 id="project-families-title">Open project families</h2><div class="project-grid">{''.join(cards)}</div></section>
</main>"""


def page_schema(
    records: list[dict], *, detail: dict | None = None, projects: list[dict] | None = None
) -> dict:
    """Return conservative JSON-LD derived only from public repository metadata."""
    if detail:
        canonical = PRODUCTION_ORIGIN + detail["route"]
        return {
            "@context": "https://schema.org",
            "@type": "Guide",
            "@id": canonical,
            "url": canonical,
            "name": detail["title"],
            "description": detail["summary"],
            "identifier": detail["key"],
            "version": detail["version"],
            "creativeWorkStatus": detail["status"],
            "keywords": detail["tags"],
            "isBasedOn": detail["source_url"],
            "mainEntityOfPage": canonical,
            "about": {
                "@type": "DefinedTerm",
                "name": detail["verification_state"],
                "termCode": detail["verification_state"],
                "inDefinedTermSet": {
                    "@type": "DefinedTermSet",
                    "name": "SherpaMD verification states",
                    "url": "https://github.com/sherpa-md/sherpa-kits/blob/main/CONTRIBUTING.md",
                },
            },
            "encoding": {
                "@type": "MediaObject",
                "contentUrl": PRODUCTION_ORIGIN + detail["raw_url"],
                "encodingFormat": "text/markdown",
                "sha256": detail["sha256"],
            },
        }

    if projects is not None:
        canonical = PRODUCTION_ORIGIN + "/projects/"
        name = "Community Projects — SherpaMD"
        description = "Working community implementations built from Sherpa Kits."
        entries = [
            {
                "@type": "ListItem",
                "position": position,
                "url": family["source_url"],
                "name": family["title"],
            }
            for position, family in enumerate(projects, start=1)
        ]
    else:
        canonical = PRODUCTION_ORIGIN + "/"
        name = "Browse Sherpas — SherpaMD"
        description = "Find a guide, give it to your AI, and build something useful."
        entries = [
            {
                "@type": "ListItem",
                "position": position,
                "url": PRODUCTION_ORIGIN + record["route"],
                "name": record["title"],
            }
            for position, record in enumerate(records, start=1)
        ]

    return {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": canonical,
        "url": canonical,
        "name": name,
        "description": description,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(entries),
            "itemListElement": entries,
        },
    }


def no_script_catalog(records: list[dict]) -> str:
    """Return an escaped, static catalog when browser JavaScript is unavailable."""
    items = []
    for record in records:
        metadata = " · ".join(
            (
                record["kind"],
                record["verification_state"],
                record["status"],
                f'{record["source_bytes"]:,} B Markdown',
                f'{record["ai_handoff_bytes"]:,} B AI handoff',
            )
        )
        items.append(
            '<li class="no-script-item">'
            f'<a href="{html.escape(record["raw_url"].lstrip("/"), quote=True)}">'
            f'{html.escape(record["title"])}</a>'
            f'<span>{html.escape(metadata)}</span>'
            f'<p>{html.escape(record["summary"])}</p></li>'
        )
    return (
        '<noscript><section class="no-script-panel" aria-labelledby="no-script-title">'
        '<h2 id="no-script-title">Browse Sherpas without JavaScript</h2>'
        '<p>The interactive filters need JavaScript, but every exact Markdown file remains '
        'available directly from this portable site.</p>'
        f'<ul class="no-script-list">{"".join(items)}</ul></section></noscript>'
    )


def no_script_detail(detail: dict, route: str) -> str:
    """Return an escaped, static detail view linked to canonical Markdown."""
    raw_href = html.escape(relative_from(route, detail["raw_url"]), quote=True)
    ai_handoff_href = html.escape(
        relative_from(route, detail["ai_handoff_url"]), quote=True
    )
    source_href = html.escape(detail["source_url"], quote=True)
    home_href = html.escape(relative_from(route, "/index.html"), quote=True)
    suggestion_query = urlencode(
        {
            "title": (
                f'[Sherpa suggestion]: {detail["title"]} '
                f'({detail["key"]}, v{detail["version"]})'
            )
        }
    )
    suggestion_href = html.escape(f"{SHERPA_SUGGEST_URL}&{suggestion_query}", quote=True)
    return f'''<noscript><section class="no-script-panel no-script-detail" aria-labelledby="no-script-detail-title">
  <a href="{home_href}">← Browse all Sherpas</a>
  <h1 id="no-script-detail-title">{html.escape(detail["title"])}</h1>
  <p>{html.escape(detail["summary"])}</p>
  <dl><dt>Type</dt><dd>{html.escape(detail["kind"])}</dd><dt>Confidentiality</dt><dd>{html.escape(detail["confidentiality"])}</dd><dt>Verification</dt><dd>{html.escape(detail["verification_state"])}</dd><dt>Lifecycle</dt><dd>{html.escape(detail["status"])}</dd><dt>Version</dt><dd>{html.escape(detail["version"])}</dd><dt>Markdown size</dt><dd>{detail["source_bytes"]:,} bytes</dd><dt>AI handoff size</dt><dd>{detail["ai_handoff_bytes"]:,} bytes</dd></dl>
  <p class="no-script-actions"><a class="button button--primary" href="{raw_href}" download>Read or download exact Markdown</a><a class="button" href="{ai_handoff_href}" download>Download AI handoff</a><a class="button" href="{source_href}">View GitHub source</a><a class="button" href="{suggestion_href}">Suggest correction</a></p>
</section></noscript>'''


def shell(
    records: list[dict], *, detail: dict | None = None, projects: list[dict] | None = None
) -> str:
    payload = [{key: value for key, value in record.items() if key != "raw"} for record in records]
    topic_options = "".join(
        f'<option value="{html.escape(tag, quote=True)}">{html.escape(tag)}</option>'
        for tag in sorted({tag for record in records for tag in record["tags"]})
    )
    lifecycle_options = "".join(
        f'<option value="{html.escape(status, quote=True)}">'
        f'{html.escape(status.replace("-", " ").title())}</option>'
        for status in sorted({record["status"] for record in records})
    )
    detail_title = (
        "Community Projects" if projects is not None else detail["title"] if detail else "Browse Sherpas"
    )
    description = (
        "Working community implementations built from Sherpa Kits."
        if projects is not None
        else detail["summary"]
        if detail
        else "Find a guide, give it to your AI, and build something useful."
    )
    route = "/projects/" if projects is not None else detail["route"] if detail else "/"
    asset_prefix = relative_from(route, "/assets/site.css")
    home_prefix = relative_from(route, "/index.html")
    body_class = "projects-page" if projects is not None else "detail-page" if detail else "catalog-page"
    detail_key = detail["key"] if detail else ""
    canonical = PRODUCTION_ORIGIN + route
    structured_data = page_schema(records, detail=detail, projects=projects)
    page_title = f"{detail_title} — SherpaMD"
    social_type = "article" if detail else "website"
    agent_discovery_links = (
        f'  <link rel="describedby" href="{html.escape(relative_from(route, "/llms.txt"), quote=True)}">\n'
    )
    if detail:
        markdown_href = html.escape(relative_from(route, detail["raw_url"]), quote=True)
        ai_handoff_href = html.escape(
            relative_from(route, detail["ai_handoff_url"]), quote=True
        )
        agent_discovery_links += (
            f'  <link rel="alternate" type="text/markdown" href="{markdown_href}">\n'
            f'  <link rel="alternate" type="text/plain" title="AI handoff" href="{ai_handoff_href}">\n'
        )
    detail_agent_guide = """<details class="agent-guide">
  <summary>How to use this Sherpa with an AI agent</summary>
  <ol>
    <li><strong>Check its state.</strong> Verified means evidence exists; draft or unverified means the outcome still needs proof.</li>
    <li><strong>Select Use with AI.</strong> Paste the copied execution request and Sherpa into a capable agent that can inspect your environment.</li>
    <li><strong>Protect the boundary.</strong> Keep private or company data inside an approved AI environment, approve sensitive actions, and require tests and evidence before accepting completion.</li>
  </ol>
</details>"""
    content = project_content(projects) if projects is not None else (
        '<main id="main" class="page"><div class="detail-shell"><section id="detail-root" '
        f'data-detail-key="{html.escape(detail_key, quote=True)}"></section>'
        f'{no_script_detail(detail, route)}{detail_agent_guide}</div></main>'
        if detail
        else f"""<main id="main" class="page">
  <section class="catalog-intro" aria-labelledby="catalog-title">
    <div><p class="eyebrow">MD means Markdown</p><h1 id="catalog-title">Find a Sherpa. Build the outcome.</h1><p>Portable guides that people can read and capable AI agents can execute.</p></div>
    <div class="bundle-actions" aria-label="Download options">
      <a class="button button--primary" href="all-sherpas.zip" download>Download all Sherpas</a>
      <a class="button" href="all-ai-handoffs.zip" download>Download AI handoffs</a>
      <a class="button" href="all-sherpas-for-ai.txt" download>Download one AI-ready file</a>
      <a class="button" href="sherpamd-portable-site.zip" download>Download this site</a>
      <a class="button" href="{SHERPA_SUGGEST_URL}">Suggest a Sherpa or correction</a>
    </div>
  </section>
  <section class="how-it-works" aria-labelledby="how-sherpas-work">
    <div class="how-it-works__heading"><p class="eyebrow">Portable build guides</p><h2 id="how-sherpas-work">How SherpaMD works</h2><p>A Sherpa is readable Markdown—not an app by itself. A capable AI agent uses it as a bounded build and validation plan.</p></div>
    <ol class="how-it-works__steps">
      <li><strong>Choose and check.</strong><span>Pick the outcome you want and read its verification badges. Draft and unverified work still needs proof.</span></li>
      <li><strong>Give it to your AI.</strong><span>Select <b>Use with AI</b>, then paste the copied request into an agent that can inspect your environment and build software.</span></li>
      <li><strong>Build safely and verify.</strong><span>Keep private data in an approved AI environment, approve sensitive actions, and require tests and evidence before accepting completion.</span></li>
    </ol>
  </section>
  {no_script_catalog(records)}
  <div id="catalog-label-guide"></div>
  <section class="catalog-tools" aria-label="Find Sherpas">
    <label class="search-field"><span>Search</span><input id="search" type="search" placeholder="Try photos, private data, Discord…" autocomplete="off"></label>
    <label><span>Type</span><select id="kind-filter"><option value="">All types</option><option value="handoff">Handoffs</option><option value="kit">Kits</option><option value="candidate">Candidates</option></select></label>
    <label><span>Verification</span><select id="verification-filter"><option value="">All states</option><option value="verified">Verified</option><option value="unverified">Unverified</option><option value="needs-retest">Needs retest</option></select></label>
    <label><span>Lifecycle</span><select id="lifecycle-filter"><option value="">All lifecycles</option>{lifecycle_options}</select></label>
    <label><span>Topic</span><select id="topic-filter"><option value="">All topics</option>{topic_options}</select></label>
    <label><span>Sort</span><select id="sort-order"><option value="verified-first">Verified first</option><option value="assessed">Recently assessed</option><option value="title">Title A–Z</option></select></label>
  </section>
  <div class="catalog-status">
    <p class="results-summary" id="results-summary" aria-live="polite"></p>
    <div class="catalog-view-actions" aria-label="Catalog view actions">
      <button class="button" id="copy-view-link" type="button">Copy view link</button>
      <button class="button" id="clear-filters" type="button">Reset filters</button>
    </div>
  </div>
  <section class="card-grid" id="catalog-grid" aria-label="Sherpa catalog"></section>
  <section class="empty-state" id="empty-state" hidden><h2>No Sherpas match</h2><p>Clear a filter or try a broader search.</p></section>
</main>"""
    )
    return f"""<!doctype html>
<html lang="en" data-route="{html.escape(route, quote=True)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{html.escape(page_title)}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <meta property="og:site_name" content="SherpaMD">
  <meta property="og:type" content="{social_type}">
  <meta property="og:title" content="{html.escape(page_title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{html.escape(page_title, quote=True)}">
  <meta name="twitter:description" content="{html.escape(description, quote=True)}">
{agent_discovery_links}  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  <link rel="stylesheet" href="{asset_prefix}">
  <script type="application/ld+json">{safe_json(structured_data)}</script>
</head>
<body class="{body_class}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="site-header__inner">
  <a class="brand" href="{home_prefix}" aria-label="SherpaMD home"><span class="brand-mark" aria-hidden="true">SM</span><span>SherpaMD<small>MD = Markdown</small></span></a>
  <nav aria-label="Primary"><a href="{home_prefix}">Browse</a><a href="{relative_from(route, '/projects/')}">Projects</a><a href="https://github.com/sherpa-md/sherpa-kits/blob/main/CONTRIBUTING.md">Contribute</a><a href="https://github.com/sherpa-md">GitHub</a></nav>
</div></header>
{content}
<dialog id="preview-dialog" aria-labelledby="preview-title"><div class="dialog-head"><h2 id="preview-title">Sherpa preview</h2><button id="dialog-close" class="icon-button" aria-label="Close preview">×</button></div><pre id="preview-content" tabindex="0"></pre><div class="dialog-actions"><button id="dialog-copy" class="button button--primary">Use with AI</button><a id="dialog-download" class="button" download>Download .md</a></div></dialog>
<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>
<aside class="reader-player" id="reader-player" aria-label="Sherpa reader" hidden>
  <div class="reader-copy"><strong id="reader-title">Sherpa reader</strong><span id="reader-progress" aria-live="polite"></span></div>
  <div class="reader-controls">
    <button id="reader-toggle" class="button button--primary" type="button" aria-pressed="false">Pause</button>
    <label class="reader-rate">Speed <select id="reader-rate" aria-label="Reading speed"><option value="0.8">0.8×</option><option value="1" selected>1×</option><option value="1.2">1.2×</option><option value="1.5">1.5×</option></select></label>
    <button id="reader-stop" class="button" type="button">Stop</button>
  </div>
</aside>
<footer><div><strong>SherpaMD</strong><span>Readable by people. Followable by AI.</span></div><div><a href="{relative_from(route, '/index.json')}">index.json</a><a href="{relative_from(route, '/llms.txt')}">llms.txt</a><a href="{relative_from(route, '/all-sherpas-for-ai.txt')}">AI-ready library</a><a href="{relative_from(route, '/all-ai-handoffs.zip')}">AI handoffs</a><a href="{relative_from(route, '/ratings.json')}">ratings snapshot</a><a href="{relative_from(route, '/CONTRIBUTING.md')}">contribute</a><a href="{relative_from(route, '/SECURITY.md')}">report security privately</a><a href="{relative_from(route, '/SHA256SUMS')}">checksums</a><a href="{relative_from(route, '/LICENSE')}">MIT license</a></div></footer>
<script id="sherpa-data" type="application/json">{safe_json(payload)}</script>
<script>window.SHERPA_DETAIL_KEY={safe_json(detail_key)};window.SHERPA_ASSET_PREFIX={safe_json(relative_from(route, '/'))};</script>
<script src="{relative_from(route, '/assets/site.js')}" defer></script>
</body>
</html>"""


def load_ratings(records: list[dict]) -> dict:
    if not RATINGS_SNAPSHOT.exists():
        return {"schema_version": "1", "generated_at": None, "submit_url": None, "ratings": {}}
    data = json.loads(RATINGS_SNAPSHOT.read_text(encoding="utf-8"))
    if not isinstance(data.get("ratings"), dict):
        raise ValueError("ratings snapshot must contain a ratings mapping")
    current = {record["key"]: record for record in records}
    for key, rating in data["ratings"].items():
        if key not in current:
            raise ValueError(f"rating references an unknown Sherpa key: {key}")
        if not isinstance(rating, dict):
            raise ValueError(f"rating must be a mapping: {key}")
        average = rating.get("average")
        count = rating.get("count")
        if not isinstance(average, (int, float)) or not 1 <= average <= 5:
            raise ValueError(f"rating average must be between 1 and 5: {key}")
        if not isinstance(count, int) or count < 0:
            raise ValueError(f"rating count must be a non-negative integer: {key}")
        if str(rating.get("version")) != current[key]["version"]:
            raise ValueError(f"rating version does not match the Sherpa version: {key}")
    return data


def build(output: Path) -> list[dict]:
    records = discover()
    project_families = discover_projects()
    if not records:
        raise ValueError("no public Sherpa files discovered")

    output = output.resolve()
    if output == REPO_ROOT or REPO_ROOT not in output.parents:
        raise ValueError("output must be a directory inside the repository")
    if output.exists():
        shutil.rmtree(output)
    (output / "assets").mkdir(parents=True)
    shutil.copy2(ASSET_ROOT / "site.css", output / "assets" / "site.css")
    shutil.copy2(ASSET_ROOT / "site.js", output / "assets" / "site.js")
    shutil.copy2(REPO_ROOT / "LICENSE", output / "LICENSE")
    shutil.copy2(REPO_ROOT / "CONTRIBUTING.md", output / "CONTRIBUTING.md")
    shutil.copy2(REPO_ROOT / "SECURITY.md", output / "SECURITY.md")
    shutil.copy2(PORTABLE_ROOT / "REHOSTING.md", output / "REHOSTING.md")
    shutil.copy2(PORTABLE_ROOT / "update-rehost.py", output / "update-rehost.py")
    shutil.copy2(PORTABLE_ROOT / "verify-rehost.py", output / "verify-rehost.py")

    for record in records:
        handoff_text = ai_handoff(record)
        record["ai_handoff_sha256"] = hashlib.sha256(
            handoff_text.encode("utf-8")
        ).hexdigest()
        record["ai_handoff_bytes"] = len(handoff_text.encode("utf-8"))
        raw_destination = output / "raw" / record["source_path"]
        raw_destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / record["source_path"], raw_destination)
        page_destination = output / record["route"].strip("/") / "index.html"
        page_destination.parent.mkdir(parents=True, exist_ok=True)
        page_destination.write_text(shell(records, detail=record), encoding="utf-8")
        ai_handoff_destination = output / record["ai_handoff_url"].lstrip("/")
        ai_handoff_destination.write_text(handoff_text, encoding="utf-8")

    manifest = {
        "schema_version": "1",
        "source_repository": "sherpa-md/sherpa-kits",
        "source_commit": source_sha(),
        "count": len(records),
        "downloads": BULK_DOWNLOADS,
        "items": [{key: value for key, value in record.items() if key != "raw"} for record in records],
    }
    (output / "index.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    ratings = load_ratings(records)
    (output / "ratings.json").write_text(json.dumps(ratings, indent=2) + "\n", encoding="utf-8")
    (output / "index.html").write_text(shell(records), encoding="utf-8")
    project_manifest = {
        "schema_version": "1",
        "source_repository": "sherpa-md/sherpa-kits",
        "source_commit": source_sha(),
        "family_count": len(project_families),
        "build_count": sum(len(family["builds"]) for family in project_families),
        "submit_url": PROJECT_SUBMIT_URL,
        "families": project_families,
    }
    (output / "projects.json").write_text(
        json.dumps(project_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output / "projects").mkdir(exist_ok=True)
    (output / "projects" / "index.html").write_text(
        shell(records, projects=project_families), encoding="utf-8"
    )

    llms_lines = [
        "# SherpaMD",
        "",
        f"> {len(records)} public Sherpa files. GitHub Markdown is the source of truth.",
        "",
        "Use each lifecycle and verification label exactly as written. A verified Sherpa has evidence for its stated scope, not a guarantee for every environment. Inspect the target, protect private data, and require tests before relying on any Sherpa.",
        "",
        "## Download and rehost",
        "",
    ]
    for download in BULK_DOWNLOADS:
        llms_lines.append(
            f"- [{download['title']}]({download['url']}): {download['contents']}"
        )
    for verification_state in sorted({record["verification_state"] for record in records}):
        llms_lines.extend(["", f"## Verification state: {verification_state}", ""])
        for record in (item for item in records if item["verification_state"] == verification_state):
            assessed = record["last_verified"] or "not recorded"
            metadata = (
                f"Stable ID `{record['key']}`; version `{record['version']}`; "
                f"lifecycle `{record['status']}`; confidentiality `{record['confidentiality']}`; "
                f"last assessed `{assessed}`; "
                f"source bytes `{record['source_bytes']}`; "
                f"AI handoff bytes `{record['ai_handoff_bytes']}`; "
                f"SHA-256 `{record['sha256']}`."
            )
            llms_lines.append(
                f"- [{record['title']}]({record['raw_url']}): {metadata} {record['summary']} "
                f"[Download AI handoff]({record['ai_handoff_url']})."
            )
    (output / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    (output / "robots.txt").write_text(
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {PRODUCTION_ORIGIN}/sitemap.xml\n",
        encoding="utf-8",
    )

    sitemap_root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for route in ["/", "/projects/"] + [record["route"] for record in records]:
        url = ET.SubElement(sitemap_root, "url")
        ET.SubElement(url, "loc").text = PRODUCTION_ORIGIN + route
    ET.ElementTree(sitemap_root).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)

    with zipfile.ZipFile(output / "all-sherpas.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for record in records:
            archive.write(REPO_ROOT / record["source_path"], record["source_path"])

    with zipfile.ZipFile(output / "all-ai-handoffs.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for record in records:
            handoff_path = record["ai_handoff_url"].lstrip("/")
            archive.write(output / handoff_path, handoff_path)

    (output / "all-sherpas-for-ai.txt").write_text(
        ai_text_library(records), encoding="utf-8"
    )

    write_checksums(output)

    with zipfile.ZipFile(output / "sherpamd-portable-site.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(output.rglob("*")):
            if path.is_file() and path.name != "sherpamd-portable-site.zip":
                archive.write(path, path.relative_to(output).as_posix())

    print(f"Discovered: {len(records)}, built: {len(records)}, downloadable: {len(records)}")
    return records


if __name__ == "__main__":
    build(parse_args().output)
