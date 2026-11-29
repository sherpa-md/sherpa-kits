# SherpaMD Portable Site

This folder contains the authored assets for a self-contained, read-only catalog. The public Markdown in `handoffs/`, `kits/`, and `candidates/` remains the source of truth.

Every published source must declare `confidentiality: public` in its front matter or catalog entry. The generated manifest, detail pages, and AI handoffs repeat that declaration, while the builder, updater, and verifier fail closed on missing or non-public items. This makes the public/private boundary independently checkable by mirrors without changing verification labels.

## Build

```bash
python3 -m pip install -r requirements-site.txt
python3 scripts/build-site.py
python3 scripts/test-site.py
```

Serve `dist/` with any static file server, GitHub Pages, Cloudflare Pages, Netlify, nginx, Apache, or an object-storage website host. `dist/sherpamd-portable-site.zip` contains the complete generated catalog, the repository's exact contribution guide, security policy, and MIT license, plus `SHA256SUMS` for every generated file; `dist/all-sherpas.zip` contains every public `.sherpa.md` source file; and `dist/all-ai-handoffs.zip` contains every generated agent handoff. Both focused archives preserve stable repository or site-relative paths. `dist/all-sherpas-for-ai.txt` contains those same handoffs in one checksummed, directly uploadable text library with a compact stable-ID index, explicit entry boundaries, and a warning not to execute every entry automatically.

Every successful GitHub Actions run also publishes all three ZIPs as a 90-day `sherpamd-portable-<commit>` artifact. Open the run, download the artifact, then follow `REHOSTING.md` inside the site ZIP. The workflow checks that the archives contain every generated detail page, raw Markdown download, and AI handoff before publishing them.

After validation succeeds on `main`, the same generated output is committed to the permanent [`portable-site` snapshot branch](https://github.com/sherpa-md/sherpa-kits/tree/portable-site). Download that branch as a [complete site ZIP](https://github.com/sherpa-md/sherpa-kits/archive/refs/heads/portable-site.zip), or clone it when a rehost needs update history. The branch is generated output; contribute source changes through `main` instead of editing the snapshot.

See [REHOSTING.md](REHOSTING.md) for local preview and hosting instructions.

The generated package also includes `update-rehost.py`. A mirror operator can use it to verify every file against `SHA256SUMS`, validate the permanent GitHub snapshot, and switch a `current` symlink atomically, so a failed, altered, or partial update never replaces the last known-good site.

The snapshot publisher does not replace the production site automatically. Production adoption requires a separate reviewed deployment.

The generated `/projects/` page discovers community project families and contributed builds directly from the repository's `projects/` folders. Listings link back to their credited GitHub sources; they never inherit a canonical Sherpa's verification state.

The catalog discovers each public Sherpa's front-matter `tags`, includes them in `index.json`, and exposes them through keyword search and the generated Topic filter. Contributors do not maintain a second website taxonomy.

Visitors can sort the filtered catalog by verification state, assessment date, or title. **Verified first** is the default and only groups files by their existing `verification_state`; it does not calculate a hidden quality score or promote draft and unverified work. **Recently assessed** uses the existing `last_verified` timestamp and places Sherpas without a recorded assessment last.

Catalog cards and detail pages display that assessment date as **Last assessed**, including an honest **not recorded** state. The date is recency context only; it never changes `verification_state` or claims that unverified work passed testing.

The **Use with AI** action tries the modern Clipboard API first and falls back to a temporary text selection for static mirrors that do not provide the secure-context clipboard permission. It reports success only when the browser confirms that one of those methods copied the instruction and Markdown.

The catalog and every Sherpa detail page explain the same three-part workflow: check the verification state, give the Sherpa to a capable AI agent, then require approved data handling, action approvals, tests, and completion evidence. Draft and unverified labels remain visible and are never promoted by this guidance.

The **Share** action opens the device's native share sheet when the browser supports it. Otherwise, it copies the Sherpa's stable detail-page link using the same confirmed clipboard paths. Each detail page includes escaped Open Graph and social-card metadata so shared links identify the correct Sherpa. It shares only the public title, summary, and link; the Markdown contents and visitor data are not transmitted by SherpaMD.

The **Listen** action uses the browser's Web Speech API to read public Sherpa narrative text aloud. It skips fenced code blocks, divides long files into smaller reliable speech chunks, and provides play/pause, stop, and speed controls in a mobile-safe player. SherpaMD does not operate a speech backend; voice availability and processing depend on the visitor's browser and operating system.

## Ratings contract

`data/ratings.json` is a portable, read-only snapshot:

```json
{
  "schema_version": "1",
  "generated_at": "2026-09-06T12:00:00Z",
  "submit_url": "https://github.com/sherpa-md/sherpa-kits/issues/new?template=rate-sherpa.yml",
  "ratings": {
    "kit:token-piggy-bank": {
      "version": "1.0.0",
      "average": 4.8,
      "count": 24
    }
  }
}
```

Keys are type-qualified stable Sherpa IDs so a handoff and its supporting kit cannot overwrite each other. A rating record must include the rated Sherpa version, average from 1 through 5, and a non-negative count. Portable copies show the snapshot but keep inline star controls disabled unless a host deliberately adds authentication, rate limiting, moderation, and a durable backend. The interface never claims a vote was saved when no backend exists.

The official snapshot links to the repository's **Rate a Sherpa** issue form. GitHub supplies authentication, durable submissions, and maintainer moderation. The form records the specific Sherpa/version, a 1–5 score, the submitter's hands-on experience, and optional sanitized evidence. Ratings measure community usefulness only; they never alter `status` or `verification_state`. A maintainer must review valid submissions and update this version-bound snapshot through a normal pull request before an aggregate appears on the site.
