# Source Discovery — search strategies per source class

A `source-gatherer` agent receives a topic and one of four source classes. This document is the playbook for each class: where to search, what query patterns to use, and what to record.

## Universal rules

1. **Never invent URLs.** Only return URLs you confirmed via `WebSearch` results or successfully `WebFetch`ed. If a search result is suspicious (no preview, malformed URL), drop it.
2. **Capture metadata at gather time.** Title, author/publisher, published date if visible, a 1-sentence "why relevant" excerpt drawn from the search snippet.
3. **Flag access constraints.** If the URL is on a paywalled domain (`*.medium.com` member-only paths, `nytimes.com`, etc.) or requires login, set `requires_auth: true`.
4. **Diversify.** Aim for 8–15 candidates per source class. More is fine; do not artificially cap.
5. **Date-bias toward recent for fast-moving topics.** For topics like web frameworks, ML, language versions: prefer sources from the last 2 years unless older ones are canonical (e.g. RFCs).

## Source class 1 — Official documentation

The most authoritative source class. Always include this class.

### Where to search

| Topic family | Likely official site |
|---|---|
| Apple platforms (Swift, SwiftUI, iOS, macOS) | `developer.apple.com` |
| Microsoft / .NET / Azure | `learn.microsoft.com`, `docs.microsoft.com` |
| Web platform | `developer.mozilla.org`, `w3.org`, `whatwg.org` |
| Python | `docs.python.org` |
| Rust | `doc.rust-lang.org`, `rust-lang.github.io` |
| Go | `go.dev`, `pkg.go.dev` |
| Node / npm | `nodejs.org/api`, `docs.npmjs.com` |
| React | `react.dev` |
| Kubernetes | `kubernetes.io/docs` |
| Linux kernel | `kernel.org`, `lwn.net` |
| RFCs / standards | `datatracker.ietf.org`, `rfc-editor.org` |
| Anthropic / Claude | `docs.anthropic.com`, `anthropic.com/research` |
| OpenAI | `platform.openai.com/docs` |

### Query patterns

```
<topic> site:developer.apple.com
<topic> documentation site:learn.microsoft.com
<topic> reference site:developer.mozilla.org
<topic> site:doc.rust-lang.org
"<canonical term>" official documentation
RFC <number> <topic>
```

### What to capture

- Section/chapter URL, not just the doc root.
- Doc version if applicable (e.g. "Swift 6.2", "React 19").

## Source class 2 — Conference talks and videos

Often the densest signal per minute. Prefer talks with transcripts.

### Where to search

| Series | Domain |
|---|---|
| Apple WWDC | `developer.apple.com/videos` |
| Google I/O | `io.google`, `youtube.com/@GoogleDevelopers` |
| Microsoft Build | `build.microsoft.com`, `learn.microsoft.com/events` |
| Strange Loop / RustConf / SwiftConf / KubeCon / etc. | `youtube.com/@<channel>` |
| ACM / IEEE talks | `acm.org`, `dl.acm.org`, `youtube.com/@AssociationforComputingMachinery` |

### Query patterns

```
<topic> WWDC site:developer.apple.com
<topic> talk site:youtube.com
<topic> conference site:vimeo.com
<topic> "transcript" site:youtube.com
```

### Transcript availability

- WWDC: every video has an official transcript at `developer.apple.com/videos/play/wwdcYYYY/NNN/`.
- YouTube: most videos auto-caption; transcripts are pasteable from the "Show transcript" panel. The `WebFetch` tool may fail on YouTube watch URLs — if so, mark `requires_auth: true` and let the user paste.
- Vimeo: hit-or-miss; check the page.

### What to capture

- Direct video URL (canonical), not a search-result URL.
- Speaker name if visible.
- Year/conference.
- Transcript URL if separate from the video page.

## Source class 3 — Articles and blog posts

Highest variance in quality. Bias toward vendor engineering blogs and well-known authors.

### Where to search

| Tier | Examples |
|---|---|
| Vendor engineering blogs | `engineering.fb.com`, `netflixtechblog.com`, `aws.amazon.com/blogs`, `cloud.google.com/blog`, `engineering.atspotify.com`, `github.blog`, `vercel.com/blog`, `stripe.com/blog/engineering` |
| Author blogs (well-known) | personal `*.dev`, `github.io`, `*.substack.com` from named experts |
| Curated lists | `news.ycombinator.com` top stories on the topic, `lobste.rs` |
| Medium | `medium.com` (flag `requires_auth: true` if `member-only` is in the path) |
| Substack | `*.substack.com` (flag `requires_auth: true` for `subscribers-only`) |

### Query patterns

```
<topic> site:engineering.fb.com OR site:netflixtechblog.com OR site:github.blog
<topic> blog post <year>
<topic> deep dive
"<canonical term>" tutorial
```

### Quality signals to weight up

- Named author with a track record on the topic.
- Linked to from official docs.
- Has code examples that match the topic.
- Recent (last 2 years for moving targets).

### Quality signals to weight down (or drop)

- Listicle title patterns ("10 things you need to know about X").
- Auto-translated content (broken syntax in English).
- SEO farms (`*.io` domains with no author info, content that reads like marketing).
- LLM-generated regurgitation (often signaled by generic phrasing and no code).

## Source class 4 — Books, papers, repos

The slowest but often the most rigorous source class.

### Where to search

| Type | Domain |
|---|---|
| Open-access books | `<book-name>.com` for free book sites, `nostarch.com` previews |
| Academic papers | `arxiv.org`, `dl.acm.org`, `ieeexplore.ieee.org`, `papers.nips.cc` |
| Open-source repos | `github.com`, `gitlab.com`, repo READMEs, `docs/` subdirectories |
| Specifications | `tc39.es` (JS), `c-rust-lang.github.io/rfcs`, `swift.org/swift-evolution` |

### Query patterns

```
<topic> arxiv
<topic> "github.com" README
<topic> language specification
<topic> design document site:swift.org
```

### What to capture

- For repos: the README URL or the specific `docs/` page URL — not the repo root unless the README is the doc.
- For papers: the abstract page (e.g. `arxiv.org/abs/...`), not the PDF, so the agent gets metadata easily.
- For books: the chapter URL if a free preview is available; otherwise mark `requires_auth: true`.

## Output shape per candidate

Each `source-gatherer` agent appends entries with this shape:

```json
{
  "id": "src-NNN",
  "url": "https://...",
  "title": "...",
  "type": "official-docs | video | article | book | paper | repo",
  "author": "... or null",
  "published_date": "YYYY-MM-DD or null",
  "why_relevant": "1-sentence excerpt from the search snippet or page",
  "requires_auth": false,
  "transcript_url": "..." 
}
```

The orchestrator merges, dedupes by URL, and assigns final ids.

## Sanity checklist before returning

- [ ] At least 8 candidates (target 10–15).
- [ ] Every URL was confirmed in a search result or WebFetch.
- [ ] No duplicate URLs.
- [ ] `requires_auth` set correctly.
- [ ] `why_relevant` is a real excerpt, not a hallucinated summary.
