# Polaris Handbook

Checked on 28 Nov 2026, updated on 8 Dec 2026. This file is for the owner and for any AI helping later. It contains no personal data, so it can live in the public app repo (for example as `HANDBOOK.md`, `AGENTS.md` or `CLAUDE.md`).

**Contents**

1. [Start here](#1-start-here)
2. [Files and where they live](#2-files-and-where-they-live)
3. [How the code is organized](#3-how-the-code-is-organized)
4. [Data model](#4-data-model)
5. [Features, tab by tab](#5-features-tab-by-tab)
6. [Saving and sync](#6-saving-and-sync)
7. [Performance](#7-performance)
8. [Health check, Nov 2026](#8-health-check-nov-2026)
9. [Troubleshooting](#9-troubleshooting)
10. [Changing Polaris safely](#10-changing-polaris-safely)

---

## 1. Start here

Polaris is a one-person planner for research, applications and classes. It is a single web page, `index.html`, and it keeps its data in a private GitHub repo. To change it, edit that one file in place, keep it as one file, and follow the rules below.

**What it is**

- Tabs: To-do (your primary work: today's list grouped by place, projects at a glance, a Note bar for general things, a Later list for to-dos that can wait, and a Calendar of opportunities: openings and deadlines, never your own schedule), Research (stages, a notebook, reading cards with notes and sims; the work lives in each stage's tool, not in a project) and Launchpad (application documents, applications and recommenders; it was called Apply, and inside the code it's still `apply`). **Compass** (your North Star line and personal rules) is a guide, not a work area, so it isn't a tab: **C** in the header's G·N·C control opens it. The **star** (the logo) is the focus switch. The week view (the old Timeline tab) is still at `#timeline`, linked from To-do. Each project opens as its own page, laid out like Research (`#project`), and there is a Library of tables.
- It runs entirely in the browser. There is no server, no build step, no framework and no npm package. It installs as an app (a PWA) and works offline.
- Data is saved in the browser on every change and synced to a private GitHub repo (`polaris-data`), using a token the owner pastes in. Uploaded files and sims live in that repo too.
- There is one user, the owner. Nothing is shared and there are no accounts.

**Rules that never bend**

1. `data.json` never goes in the public app repo. Personal data lives only in the private data repo and in the browser.
2. The public files hold no personal content. That means no names of mentors or other people, no research specifics and no project or mission details. Any built-in sample text stays generic. Run the privacy check before every release (section 10).
3. Polaris talks to GitHub and to nothing else of yours. (Google Calendar sync and the Backup window were removed on 4 Dec: the owner reads and restores `data.json` directly in the data repo.)
4. The To-do list stays separate from Compass and Research. They share no items and no links. Compass is a guide, never a work log.
5. Sims and uploaded HTML, SVG or XML files never run as Polaris pages. They open in a new tab inside a sandboxed frame without `allow-same-origin`, so they can't reach Polaris storage or the GitHub token. Python sims run the same way: their worker starts inside a hidden sandboxed frame (`pyFrame()`), so the sim's code has a sealed origin of its own, and Polaris only takes plain base64 back as a plot. Polaris shares its site (`<account>.github.io`) and its browser storage with every other GitHub Pages site of the same account, so none of them may load scripts from anywhere else.
6. `data.json` changes by hand only through git on a fresh clone (clone, edit, add 1 to `rev`, commit, push), never through GitHub's upload page: git refuses a push that starts from an old copy, and the upload page doesn't. On 2 and 3 Dec, uploads made from older copies undid finished work.
7. Simple beats clever: no clutter, no counts or badges nobody needs, and no repeated text. Controls stay hidden until they're needed (icons on hover, "+ Add" links that open a small form).
8. The app ships as one file named exactly `index.html`.

**How an AI should work on it**

- Read sections 3 and 4 before editing anything.
- Every new saved field must also be added to `normalize()` (or to `normThesis()` for Research). Otherwise it is silently dropped on the next load.
- Change saved data only through `commit(fn)`, or through `thQuiet(fn)` while the owner is typing. Views are rebuilt from `state`, so never treat the page as the data.
- Escape every user string with `esc()` before it goes into HTML. Markdown goes through `mdToHtml()`, which is already safe.
- Test in a real browser with the console open, at laptop and phone width, and run `polaris-smoke-test.py`. Then run the privacy check.
- Keep the owner's style: plain words, short labels, and fewer controls rather than more. Ask before adding a feature.

---

## 2. Files and where they live

| File | What it is | Where it lives |
|---|---|---|
| `index.html` | The whole app: CSS, HTML template and one script (about 783 KB, or 217 KB gzipped) | Public app repo, served by GitHub Pages |
| `sw.js` | The offline helper (service worker), which caches the app | Public app repo, next to `index.html` |
| `manifest.webmanifest` | App name, colors and icons for installing | Public app repo |
| `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` | App icons (`icon-192.png` is also the touch icon for iPhone home screens) | Public app repo |
| `polaris-sync-test.py` | Sync and data safety, with a fake GitHub: two tabs, a slow first read, a long reading list, Today's order, a damaged browser copy, a full browser (online and offline), a browser too small for the board, more than 3,000 notes, and two devices editing the To-do note; with a copy of `data.json`, also a round trip and a two-device merge of the real board | Public |
| `polaris-feature-test.py` | Comments on notes, the shortcuts and Esc, dragging between Today and Later, sealed Python sims (fake Pyodide), project kinds in the Library, deleting a project with its note files, search (cards, comments, Important, any word order), papers (links without a DOI, duplicates, Find by title, with a fake Crossref), numeric dates, .bib symbols, AoE, and hard days (one thing first, no counts, Start fresh, also with Later almost full), and the high-priority star on calendar entries | Public |
| `polaris-smoke-test.py` | Automated check of every tab (Launchpad too), a project page, Research's reading cards and Copy as LaTeX on every note, N, and the Later list, with a fake GitHub (no personal data) | Public app repo (optional) |
| `POLARIS-HANDBOOK.md` | This handbook | Public app repo (optional) |
| `data.json` | The board: every project, task, note and setting | **Private** data repo only |
| `files/YYYY-MM/xxxxxx-name.ext` | Files attached to reading cards, notes and chats (up to 25 MB each) | **Private** data repo |
| `sims/<sim-name>/xxxxxx-name.ext` | Sim files (HTML, or Python and its data) | **Private** data repo |
| Browser storage | An offline copy of the board, the token and small settings (section 4) | Each browser |

**Deploying a change**

1. Commit the new `index.html` (and `sw.js` or the manifest if they changed) to the public repo.
2. GitHub Pages republishes it within about a minute at `https://<user>.github.io/<repo>/`.
3. Open the site and reload once. The offline helper fetches from the network first, so the new version appears straight away when online.
4. To undo a release, revert the commit in the public repo.

---

## 3. How the code is organized

```mermaid
flowchart LR
  subgraph Browser
    V["Views and dialogs<br/>(index.html)"] -->|"every change"| C["commit(fn)"]
    C --> S[("state")]
    C --> R["render()"]
    C --> Q["scheduleSave()"]
    Q --> L[("localStorage<br/>kepler:v1")]
    Q --> P["ghPush()"]
    W["sw.js<br/>offline copy"]
  end
  P <-->|"REST API, token"| G[("Private GitHub repo<br/>data.json, files/, sims/")]
  V -.->|"on first use"| CDN["CDNs: Google Fonts,<br/>KaTeX, Pyodide"]
```

Each change to the board runs `commit()`, which updates `state`, redraws the page and then saves. Saving writes a browser copy and a GitHub commit.

**One file, three parts**

- CSS, inside `<style id="app-style">` (lines 10 to about 1500)
- An HTML shell, inside `<template id="app-shell">`, which is cloned into `#app` at start
- One script, inside `<script id="app-script">`: an IIFE written in plain ES5 style (`var` and `function`) with `'use strict'`

Line numbers drift as the file changes, so search for the section markers below instead.

| Search for | What's there | Key functions |
|---|---|---|
| `= constants =` | Icons, link types, `LS_KEY`, `TITLE_MAX` | `cleanUrl`, `linkInfo` |
| `= helpers =` | DOM, escaping, dates and time zones | `$`, `$$`, `esc`, `uid`, `addDays`, `zonedMs` |
| `= state =` | The `state` and `ui` objects, loading and migrating data, and reading what's typed or pasted into add bars | `normalize`, `loadLocal`, `forgetSync`, `parseWhen` (dates and weekly repeats), `WHEN_MD`, `repOk`, `repNext`, `splitTaskInput`, `pastedLines` |
| `= saving =` | The change and save loop, and the status line | `commit`, `scheduleSave`, `trySave`, `setStatus`, `cacheLocal` |
| `= GitHub sync` | The GitHub API, files, merging, connecting and the token's end date | `ghGet`, `ghPut`, `ghPull`, `ghReconcile`, `ghMerge`, `merge3`, `mergeLines`, `mergeBlocks`, `ghPush`, `syncSave`, `openSync`, `ghSeenExp` |
| `= rendering =` | Choosing a view, reminders, the Timeline and the Library | `render`, `renderReminders`, `renderBoard`, `renderTables` |
| `= to-do =` | Today's lists, Projects at a glance, places on Today, focus, the waited line and its Sort window, the bumblebee line, N, and Compass (the To-do note and the Later list live next to the Research header code: search for `the To-do note` and `= Later`) | `todoLists`, `renderTodo` (with `ui.todayAll` and the `td-rest` action for hard days), `quickDone`, `waitAct`, `openSortWaited`, `freshStart`, `openPickDay`, `hardDay`, `laterSync`, `initLater`, `openLaterItem`, `BEE_HTML`, `calmOpen`, `calmClose`, `skyStart`, `skyFx`, `introOpen`, `renderCompass`, `focusSync`, `focusTarget` |
| `= Thesis:` | Research: stages, `TH_TOOLS`, the header (Look back), the notebook, Markdown, marks, cards, sims; also the Launchpad tab (`apply` in the code), which reuses the notebook | `normThesis`, `renderThesis`, `renderThHead`, `lbToday`, `renderThList`, `thHit` (search), `thNbOrder`, `thNbSort`, `renderThPage`, `mdToHtml`, `htmlToMd`, `thCardHTML`, `thRefByTitle`, `thBib`, `texSym` |
| `run a sim's Python` | The Pyodide worker inside a sandboxed frame, and sealed HTML pages | `pyFrame`, `pyPost`, `thRunSim`, `thRunMsg`, `thOpenSealed` |
| `= drag to reorder =` | Dragging lists by pointer (hold to drag on phones), and quick tasks between Today and Later | `dragDown`, `dragZones`, `dragOver`, `applySort` |
| `= modal =` | Dialogs | `openModal`, `closeModal`, `confirmDialog` and every `open…` dialog |
| `= project window =` | A project as a page, in the notebook's place (like Launchpad) | `hubParts` (header bits, tasks, files, activity, archive), `pjCardBody`, `pjField`, `pjHeadHTML`, `renderPjList`, `pjPageHTML`, `openHub` (opens the page), `closeHub` (goes back) |
| `= events =` | Wiring (runs once) | `mount` |
| `= boot =` | Start-up order | `start` |

**The core loop**

- `commit(fn)`: runs `fn(state)`, adds 1 to `state.rev`, then calls `render()` and `scheduleSave()`.
- `thQuiet(fn)`: used while typing. It changes `state` with no redraw, then saves 500 ms after the last keystroke.
- `render()`: redraws the header, reminders, the quick-add bar and the current tab from `state` plus `ui`. It also runs `autoEndPass()`, which ends projects whose deadline has passed.
- `renderThPage()`: skips redrawing while the owner is typing in that page. It also skips when nothing changed, using a cache key from `thPageKey()`, and during drags (`ui.thDrag`).
- `mode` is `pending` at start, then `github` (connected) or `local` (this browser only). The old code for running inside Claude (`artifact` mode, `window.claude`, `HEAD`, `buildDocument()`) was removed on 3 Dec; its leftovers (`inViewer`, the read-only mode, the embedded `board-data` and the sample board) went on 6 Dec.

**Conventions**

- All user text goes into HTML through `esc()`. Markdown goes through `mdToHtml()`, which escapes everything and only allows `http(s)` links.
- Events use delegation. Containers get one listener each, set up once in `mount()`, `initThesis()`, `initDrag()` or `initCompass()`. Buttons carry `data-act="..."` plus `data-id`, `data-pid` or `data-k`.
- Dialogs use `openModal({ draw, onClick, onSubmit, onInput, onClose, wide })`. `confirmDialog({ title, body, yes, danger, onYes })` escapes the title, but **not the body**, so escape any user text you put in the body.
- The phone back button closes the top dialog or page through `layerOpen` and `layerClosed`, which add history entries.
- Small state that isn't saved lives in `ui` (open cards, folded groups, forms that are open).
- **Colour: one theme, "Star Chart"** (8 Dec; it replaced Mission Blue, which ran from 1 Dec), set in `:root` and chosen for focus. It takes after the *Cheonsang Yeolcha Bunyajido*, the Korean star chart carved in black stone in 1395, which is drawn around the pole star: Polaris at the centre of the sky. Why these colours: blue supports an open, approach mindset while red signals danger and avoidance (Mehta & Zhu, *Science* 2009; blue also helped difficult detail work in a 2016 follow-up); saturated, bright colours raise arousal (Valdez & Mehrabian 1994; Wilms & Oberfeld 2018); and on dark surfaces saturated colours "vibrate" and strain the eyes, so dark themes use light, softened tones (Material Design dark theme). So: the sky and surfaces are *jjok*, Korean indigo dye, deepened to an ink-stone night (`--space` `#090c1a`, `--panel` `#111526`, `--panel-2` `#191d32`, `--rule` `#2a3049`); body text is *hanji*, warm mulberry-paper white (`--ink` `#eee7d9`), and quiet text stays a cool grey (`--muted` `#a5a8b9`); one accent, jjok lightened and softened (`--accent` `#abb6f3`, `--accent-hi`, `--accent-rgb` for tints, `--on-accent` for text on it) for where you are and what you can act on; and colours that only mean something: celadon green `--ok` `#90cdb7` (done, on pace; the jade of Goryeo celadon), amber `--warn` `#e8b872` (soon, overdue, behind, waiting, quiet) and softened red `--stop` `#f27a66` (remove, ended, failing). Overdue is amber, not red (4 Dec): the Sort line for tasks that waited already deals with an overdue task, and red pushes toward avoidance (Mehta & Zhu 2009), so red stays for things that are truly wrong. Red never decorates, so when it shows, it matters. One warm spark: `--ember` `#ff6c0c` (orange) is the core of the Polaris star and is used nowhere else; it never means anything, so it never competes with amber. Star gold (`#f0c46c`, `--gold` since 8 Dec) is the focus star's steady shine, the bee's colour and a high-priority opportunity's star; it never means soon or wrong. The colours were moved over in OKLCH: every blue-grey kept its lightness, dark ones went toward indigo, bright text toward hanji, so no text lost contrast (body text 14.7:1, `--muted` 7.7:1 on the panels; the faint hint greys are as before). Write new colours as these variables (`rgba(var(--accent-rgb),.1)` for a tint), never as a new hex. Project colours `--c0` to `--c6` are light, softened tones of equal weight: indigo, teal, lavender, amber, green, rose, sky. The sky has an indigo haze above and a faint purple-blue one below (the calmest hues). The logo is a white star with a soft glow and the orange ember at its heart; faint rings of the 1395 chart sit around it (`.logo-btn::before`, a small SVG inside the CSS: the circle of stars that never set at Seoul's latitude, the equator, the off-centre ecliptic, the 28 lodges as spokes, the 365 marks and the Big Dipper; drawn once, never moving; smaller and fainter on phones). Under the name, 북극성 ("Polaris" in Korean, `.title-ko`). The same star with its ember is on Compass's North Star line, N and the intro. The app icons (`icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, plus the favicon inside `index.html`; the touch icon is `icon-192.png`) are the star with its ember inside the chart's rings on the indigo night. The stars in the skies stay starlight white, and the yellow highlighter pen stays yellow on purpose.
- Files from the data repo that can run code (HTML, SVG, XML) open only through `thOpenSealed()`, never as a same-origin `blob:` page.

---

## 4. Data model

`data.json` is the board as one JSON object. `normalize()` defines its exact shape: it fixes types, applies limits and drops unknown fields. Strings are cut to the limits shown.

**Top level**

| Field | Meaning |
|---|---|
| `v` | Format version (2) |
| `rev` | Revision counter; goes up by 1 on every change |
| `title` | Kept for older boards; not shown or editable since 4 Dec (the header always says Polaris) |
| `areas[]` | `{id, name}` project kinds: `research`, `application`, `class` |
| `mission` | `{title, goals[]}`: `goals[0].title` (120) is the North Star line on Compass; `title` and any other goals are legacy and not shown. Every version keeps this shape, so older devices never drop the line |
| `projects[]` | Projects, below |
| `updates[]` | Timeline entries ("what I did"), below |
| `tasks[]` | Quick to-dos with no project, below |
| `compass[]` | `{id, stage, title(120), text(1500), from(80)}`; stage is `always`, `choose`, `gap`, `build`, `share` or `feedback` |
| `compassTests[]` | Idea checks: up to 15 strings, used by Topic candidates |
| `thesis` | Everything in Research, below (Launchpad's notes live here too, as pages with `space: 'apply'`) |
| `note` | The To-do note, plain text (20000) |
| `opps[]` | The opportunities calendar (8 Dec): `{id, title(120), date, kind: opens \| due \| event, place: research \| apply, created}`, plus `url`, `note` (1000), `exp` (true: a projected date, not announced yet), `pri` (true: high priority, 8 Dec) and `watch` (`{url, look(200)}`: a page the morning watcher checks; `look` is the words that mean it's out, `|` for "or"), each saved only when set. 200 at most; dropped a year after their date. What you add by hand, plus what the scheduled opportunity watcher adds (ids starting `opp-w-`; see the data repo's README): Launchpad applications and the data repo's grad-school schedule are read, not copied |
| `later[]` | The Later list: `{id, title(300), url, created, done, doneAt}`, in your order (300 at most; finished ones are dropped 30 days after `doneAt`). No dates, by design |
| `apply` | `{docs[], todo[], recs[]}`: Launchpad's to-do `{id, title(200), created, done, doneAt}` (60 at most; finished ones are dropped after 30 days), its documents `{id, name(80), url, status: draft \| review \| final, refs[]}` (each reference `{id, title(120), u}` for a link or `{id, title, f, n, s, t, sha}` for a file; 20 at most) and recommenders `{id, name(80), role(80), note(300), status: todo \| asked \| yes \| sent, asked}` (30 of each at most) |
| `reviewWeek` | Monday of the last weekly review |
| `dayOrder` | `{day, ids[]}`: today's manual order on To-do |
| `focus` | The tab you're focused on: `todo`, `thesis` (Research) or `apply` (Launchpad), or empty. Set and cleared with the star; lasts until you tap it again, on every device |
| `gcal` | Removed on 4 Dec with Google Calendar; `normalize()` drops it on the next save |
| `kindsV` | Migration marker (3) |

**Project**: `id`, `name` (80), `color` (0 to 5; research is always 6), `start`, `ended` (a date or null), `endedBy` (`'deadline'` or null), `deadline` (a date), `deadlineAt` (the exact moment in ms, when a time was given), `deadlineTz`, `parked` (a date or null), `area`, `goal`, `pointsTotal`, `milestones[]`, `links[]`, `notes` (always empty; old notes became updates), `created`,  `rstage` (the research stage id, on old research projects only) and `resume` (300: the **Left off** line, where you stopped, shown when you come back). Research projects are no longer made: on load, `thFoldResearch()` turns a running one's open tasks (not steps, not done ones) into items of its stage's first list (Reading cards for Literature review; ids `rt<taskId>`, so devices agree and nothing doubles), and closes it as an ordinary project, kept in the Library. In Topic selection or Results, which have no such list, it becomes an ordinary To-do project instead. Old ended research projects keep their area.

**Milestone** (shown as a "task"; a "step" when it has a parent): `id`, `title` (300), `status` (`todo`, `doing`, `waiting` or `done`), `done`, `doneOn`, `doneAt`, `date`, `time`, `at`, `tz`, `today` (the date it was pulled onto today's list), `url`, `rule` (1500), `points`, `parent` (the id of its task) and `waitSince`.

**Update**: `id`, `projectId`, `date`, `text` (2000) and `created`. It also has `task` when it was made by ticking a milestone, and `piece` when it's about one task.

**Quick task**: `id`, `title` (300), `url`, `day`, `time`, `done`, `doneOn`, `doneAt`, `created`, `place` (`'research'` for a quick task that belongs to Research; saved only when set, so every other quick task is in **Other**) and `rep` (5 Dec: a weekly task's weekday, 0 = Sunday to 6 = Saturday; on open tasks only, saved only when set). Finished ones are deleted 30 days after being done.

**Project link** (files and links): `id`, `url`, `title` (120), `kind` (`link`, `file` or `published`), `notes` (5000) and `added`.

**Thesis (Research)**

| Field | Meaning |
|---|---|
| `title`, `question`, `advisor`, `due` | Shown in the Research header |
| `next` | Old **Next time** line (300). Research no longer shows it; whatever was written there is kept |
| `resume` | Research's **Left off** line (300), in the header and on Today's Research place |
| `stage` | Current stage: `lit`, `topic`, `proposal`, `method`, `results`, `writing` or `defense` |
| `canvas` | `{forest, gap, leaf, method, scope, risks}`: the Research canvas (4000 each) |
| `pages[]` | Notebook pages and card notes, below (no cap since 8 Dec: past 3,000 the newest used to be dropped) |
| `marks[]` | The Important page: `{id, page, text, created, q, pre, suf}` (no cap) |
| `topics[]` | Topic candidates: `{id, title, status (exploring, chosen or dropped), checks[], notes, umb, created}` |
| `umbrellas[]` | Topic groups: `{id, name, created}` (4 at most in the UI) |
| `journal[]` | Removed on 4 Dec with the Journal (the owner no longer used it). `normThesis()` drops it, so it leaves the board on the next save; the entries are in the data repo's history |
| `lists{}` | Stage lists keyed `stage.list`, below |
| `groups{}` | `{'lit.papers': [{id, name}]}`: reading-card groups (12 at most) |

**Page**: `space` (absent for a Research page; `apply` for a Launchpad note with `doc`; `proj` for a project's note, with `pj` (the project) and `pm` (its task, or null for the whole project)), `id`, `title` (160), `kind` (`note` or `chat`), `source` (`claude`, `chatgpt` or empty), `stage`, `created`, `updated`, `parked`, `blocks[]` of `{role: you | ai | note, text, at}` (`at`: when a follow-up was added; note blocks after the first are follow-ups), `proj` (old: the research project it belonged to; new pages get null and nothing shows it), `card` (`'lit.papers|<cardId>'` for a reading card's note), `ord` (a card note's place under its card, or a notebook page's place in its section; set when you drag, absent until then) and `pin` (whether a card note is pinned; 2 pins per card at most), `files[]` (attached files, the same `{f, n, s, t, sha}` shape as a card's files; 12 at most, saved only when there are some), and `ann[]`. Each `ann` entry is a highlight: `{id, kind: yellow | red | done | tyellow | tred | strike | fade, q, pre, suf}`, found again in the text by the quoted words plus some text on each side. A comment is an `ann` entry with `kind: comment` and three more fields: `c[]` (the thread, each `{id, text (4000), at, ed}`; `ed` is when it was last edited), `res` (when it was resolved; 0 while open) and `u` (its last change, for redraws). A comment with no messages is dropped.

**Stage lists** (`thesis.lists`): `proposal.sections`, `proposal.feedback`, `lit.papers` (reading cards: no limit, it's an archive that grows), `method.chain`, `results.runs`, `writing.chapters`, `writing.feedback`, `defense.prep`, `defense.questions` and `sims.list`. Each item is `{id, title (300), status, f: {field: text}, created}`. Reading cards and sims also have `links[]`, where each entry is either a link `{u, n}` or a file `{f: repo path, n: name, s: size, t: type, sha}` (12 per card). Reading cards have `g` (their group), `take` (a one-line takeaway, 300; only when filled), `focus` (how to read it: skim or full read, and which sections, 300; only when filled) and `ref` (only once the paper's details are filled in), and their status is `toread`, `reading` or `carded` (Read). `ref` is `{key, type, authors[], title, year, venue, vol, num, pages, pub, doi, arxiv, url}`: `key` is the cite key (unique across cards; `normThesis()` adds a letter if two devices made the same one), `type` is a BibTeX type (`article`, `inproceedings`, `incollection`, `book`, `phdthesis`, `techreport` or `misc`), each author is `"Family, Given"` (an organisation is kept whole in braces, like `{NASA}`), and empty fields aren't saved. Sims have `p` (the reading card they belong to). `TH_TOOLS` in the code defines each list's statuses and fields.

**Browser storage keys**

| Key | Holds |
|---|---|
| `kepler:v1` | Offline copy of the board |
| `kepler:github` | `{repo, branch, path, token, exp}`: the GitHub connection for this browser; `exp` is the token's end date (optional) |
| `kepler:v1:sync` | `{sha, rev, repo, path}`: the GitHub version this browser last matched (used for merging) |
| `kepler:v1:view` | Last tab |
| `kepler:v1:dismissed` | Reminders dismissed in the last week |
| `kepler:v1:corrupt` | A saved copy that couldn't be read, kept untouched |
| `polaris:backup` | One automatic copy of the board from before a merge or a replacement by GitHub's board (the only copy of edits that never reached GitHub). The sync notice that mentions it has **Download it**; **Dismiss** on that notice removes the copy (8 Dec: it took the browser room the board needs). There is no Backup window any more |
| `polaris:th-page`, `polaris:th-src` | Last Research page; last chat source |
| `polaris:ap-page` | Last page open in Launchpad |
| `polaris:pj` | The project page last open (so a reload on `#project` comes back to it) |
| `polaris:fnote-open` | Whether the To-do note was left open |
| `polaris:later-open` | Whether the Later list was left open |
| `polaris:cal-open` | Whether the Calendar was left open |
| `polaris:opp-ext` | `{sched[], found{}}`: the last copy of the data repo's `mail/schedule.json` and `mail/found.json`, so the calendar works offline |
| `polaris:place` | `{day, id}`: the place open on Today (a project id, `research` or `other`). Only for that day: a new day starts with every place open |
| `polaris:jdraft` | Removed with the Journal; `initCompass()` deletes any leftover draft |
| `polaris:calm-min` | The N page's last length (5 or 10 minutes) |
| `polaris:intro` | The 4-hour block the intro last showed (`YYYY-MM-DD-b`, where `b` is 0 for midnight to 3:59 up to 5 for 8 pm to 11:59) |
| `polaris:lookback` | `{day, ref, off, seen{}}`: today's Look back item (`p:<pageId>`, `m:<markId>` or `c:<cardId>` for a reading-card takeaway), whether it was put away, and the day each item last came back (kept 60 days) |
| `polaris:gcal-token`, `polaris:gcal-rev` | Removed with Google Calendar; deleted at start-up if any are left |

---

## 5. Features, tab by tab

**Header**: the star (the focus switch, below), the name **Polaris** (not editable since 4 Dec; since 7 Dec a tap on it plays the intro again), the tabs (To-do, Research, Launchpad), the status line, **+ New project** (on To-do and the week view; Research has no projects, Launchpad has its own **+ Application**, Compass is a guide), one quiet **G · N · C** control and the ⋯ menu (Library, Weekly review, Parking lot). **G** is GitHub sync: when synced, all three letters turn green together, so the whole control says "synced" (4 Dec, the owner's choice; before, only G lit). Tap **G** for the sync window. **N** opens N to settle in before work, and **C** opens **Compass** (a blue line under C while you're on it). The control has a solid panel behind it, so sky stars don't show through the letters. Code: `ghSub()` toggles `is-on` on `#sync-badges` as well as on `#sb-g`; the `.gnc` styles. The three letters read as GNC, guidance, navigation and control, and sit in one bordered control with thin dividers instead of three separate buttons (4 Dec, the owner's choice). The tabs carry no counts (To-do's count lives in its Today heading only, and hides on hard days), and the browser tab title is always just "Polaris". On phones G·N·C sits on the first row next to + New and ⋯, and the tabs have the second row to themselves. On phones the small controls have taller tap areas than they look (5 Dec): G·N·C 41 px (an invisible `::after` on each letter), place names 34 px and Note, Later and Weekly review 36 px (padding with matching negative margins), up from 22–23 px; WCAG 2.2 (2.5.8) asks for 24 px at least. Code: the phone block after the `.gnc` styles.

**Reminders** (To-do): on a normal day To-do shows **no reminder cards**. Too many tasks in Doing, too many projects in orbit, tasks waiting 7 days or more, projects gone quiet with something due soon, and last week's recap all live in the **weekly review** now, where they're read once a week instead of every time To-do opens (4 Dec; single-focus users named these cards as their one stressor in the panel). What still shows, because it needs you now: a project that just reached its deadline, notices about your data (a merge, a damaged copy, a full browser) and the GitHub token warning (from 7 days before the token's end date, with **Renew**). A few also show on Timeline and the Library. Compass and Research never show reminders. Until you've done this week's review, a quiet **Weekly review** word sits next to Note and Later, any day of the week except during focus and on hard days (`#td-review`; 5 Dec: it used to hide after Wednesday, and the lazy-user simulation found it was skipped in about 6 weeks of 8).

**To-do**: the add bar reads dates from the end of what you type ("call the office fri 3pm"), and weekly repeats ("problem set every fri 5pm", below). Numbers like `12/15` are read only after **due**, **by**, **on**, **deadline**, **until** or **before**, or with a year (`12/15/26`, `2026/12/20`), so "kp 3/8" stays a gain; month or day first follows the browser's own date order, and dotted dates (`15.12.2026`) are day first everywhere (8 Dec). A weekday right after "the", "a", "an", "my", "our" or "your" ("with the sat", "at the sun") and **SAT** or **SUN** in capitals aren't read as days. Code: `WHEN_MD` and the numeric branch in `parseWhen()`. The chip under it shows what it understood, and × keeps the text as typed. A pasted link becomes the task's link. The project list next to it has **Research** too, for a quick task that belongs there. Sections: **Today** (overdue, due, pulled in with the sun button, and quick tasks; drag to reorder; grouped by place, below), finished items as faded stars for 3 hours (`STAR_HOURS`; the last hour counts down in minutes), folded under one **Done** line with their count (tap to open or fold; folded every time Polaris opens, since `todoShowDone` lives only in memory; active tasks are never folded), **This week** (the next 7 days; hidden when empty) and **Next steps** (the first open task of each project with nothing scheduled). Research and parked projects stay off this tab.

**Places and where you left off** (4 Dec): **Today** groups its work by place: each project, **Research** (quick tasks added for Research) and **Other** (every other quick task), each with its colour dot. Tap a place's name to work there: it opens first with its tasks, the others fold to one line each (name and next task), and the add bar's project list starts on that place, so new tasks land where you're working. The open place has a **Left off** line: one sentence for where you stopped, saved as you type and shown again the next time you come back (also in the project page's header and the Research header). **Notes** (or **Notebook** for Research) opens that place's notes. To switch, tap another place; **Show all** opens every place again. There is no mode to turn on or off: a tap is the whole switch, and a new day starts with every place open (`polaris:place`). Inside a place, rows don't repeat the project's name. Drag works inside a place and keeps the rest of the day's order. Why: seeing other work keeps its goals active and pulls attention back to it (Altmann & Trafton 2002; heavy multitaskers are the most distracted by what's irrelevant, Ophir, Nass & Wagner 2009), and a written note of where you stopped makes coming back faster (Trafton et al. 2003) and leaves less of the last task in your head (Leroy & Glomb 2018). Code: `placeOf()`, `placeGet()`, `placeSet()`, `placeName()`, `placeSel()`, `resumeOf()`, `resumeHTML()`, `todayPlacesHTML()` and `rowsHTML()` in `renderTodo()`, the `td-place` action, `initResume()`, the `.tdp*` and `.rs-*` styles; `renderTodo()` skips redrawing while you type in a Left off box.

**Focus: the star** (4 Dec, the owner's request: "a push button that hides the other tabs", "one step more for a clearer work block, no time limits", "let it shine yellow when focusing"): tap the star (the logo, top left) and only the tab you're on stays: To-do, Research or Launchpad. The star turns star gold (`#f0c46c`, the bee's gold) with a steady glow, never blinking, until you tap it again. From Compass or another page, the star focuses the last of the three tabs you worked in; on a project's page, the tab it belongs to (application projects: Launchpad). While focused: the other tabs hide, and opening one (by link or address) lands back on the focused tab; Compass (C) stays reachable, since it's a guide; project pages of the focused area open; the ⋯ menu drops Library, Weekly review and Parking lot; and the Weekly review word on To-do hides. **To-do focus is work only**: Today, This week, Next steps and Projects at a glance leave out Research tasks and application projects (and Week view). Only one thing breaks through: another area's **final deadline today**, as one quiet line under the header. Note and Later stay on To-do. There is no timer, no countdown and no time limit: focus lasts until you tap the star, across reloads and days. It's saved with the board (`focus`), so every device follows, and ending it anywhere ends it everywhere. The quick place tap on Today stays as the light switch inside To-do. Why: in a field study, blocking distractions raised how focused and productive office workers felt, most for those who felt less in control of their work (Mark, Czerwinski & Iqbal, CHI 2018); it's opt-in because those who already felt in control reported a higher workload with it on (same study). Code: `FOCUS_HASH`, `FOCUS_NAME`, `focusId()`, `areaOf()`, `workItem()`, `focusViewOk()`, `focusTarget()` (with `lastWork`), `focusSync()` (tabs, menu, the star's state, `#focus-dl`), `focusStart()`, `focusEnd()`, `#btn-focus`, the `.logo-btn` styles; `trackHTML(T, workOnly)`.

**Tasks that waited** (4 Dec, replacing Pick a day on each row): carried tasks show no day counts and no special style. When tasks have waited in Today for 2 days or more (a quick task counted from the day it was planned for; a project task from its overdue date, or from the day it was pulled in with the sun), one quiet line at the top of Today says so ("Two tasks waited a while · Sort them"). It opens one window listing them, each with **Today**, **Tomorrow**, **Next week**, and **Later** / **Let go** (quick tasks) or **No date** (project tasks, back to Next steps). Each choice takes the row away; the window closes when none is left. When two or more quick tasks waited, the window starts with **Start fresh: the quick ones to Later**: one tap moves every waited quick task to Later, where nothing has a date; weekly ones stay (their repeat would be lost) and so do project tasks, since their dates belong to the project. If Later has room for only some, it moves what fits and says how many stay. Never automatic (8 Dec, later; `freshStart()`). Why: after days away, fifteen decisions stand between you and your list; putting things where they can wait frees the mind of them (Masicampo & Baumeister 2011), and people take up their goals more readily after a fresh start (Dai, Milkman & Riis 2014). An overdue project task gets the picked day as its new date; one only pulled in comes back on that day. Overdue project tasks keep their amber "was due" date. Why: a pile of carried tasks with counts is the top reason low-motivation users drift away (ostrich effect: people avoid looking at bad news, Karlsson, Loewenstein & Seppi 2009), and making one specific plan quiets an unfinished task (Masicampo & Baumeister 2011). Code: `waitedDays()`, `waitedItems()`, `waitedWords()`, `waitAct()`, `openSortWaited()`, the `td-sort` action, `.td-waited` and `.sw-*` styles.

**Projects** (bottom of To-do's side column): every project To-do covers (not research, not parked), soonest deadline first, with days left (amber when within a week or behind) and a progress bar of tasks done. **Behind** means one of its dated tasks or steps is overdue, nothing else: a project that has just started isn't behind because few of its tasks are done yet (early on, seeing what's done motivates more than seeing what's left; Koo & Fishbach 2012). **On pace** means it has dated tasks and none is overdue; a project with no dated tasks shows neither (`paceOf()`). The same rule drives the week view and the project page. Tap one for its project page. **Week view** opens the old Timeline, which is no longer in the tab bar.

**The To-do note**: the quiet word **Note** right under To-do's add bar (next to **Later**), for anything that isn't research: errands, ideas, general to-dos. Folded, it's just that word, with no box and no preview, so nothing there looks like a task; hovering shows the note's first line. Tap it to open the note in place (it grows as you write, up to about two thirds of the screen). It's plain text, saved as you type and synced like everything else. It starts folded unless you left it open last time; tap **Note** again or press Esc to fold it. Note and Later open one at a time: opening one folds the other (4 Dec: they used to be two full-width bars, which looked like floating tasks). A research page that's really a general note can go there with **⋯ → Move to To-do note** (not offered for card notes, Launchpad notes or pages with files): its text is added to the end of the note and the page leaves the notebook. A page that belongs to a project (work notes written in Research) moves with **⋯ → Move to a project…**: it becomes one of that project's notes, text, files and highlights included (`thMoveToProject()`, the `th-to-proj` action; the project you're working in is picked already).

**Calendar** (8 Dec, the owner's request: "only for opportunities, don't calendar my schedule"): the third quiet word under the add bar, after Note and Later (one of the three open at a time; Esc folds it; it starts folded unless you left it open). It's a month grid: ‹ and › change month, the month's name goes back to this one, and a tap on a day lists that day (tap again, or **All of …**, for the whole month). Each day shows up to three dots: blue for Launchpad, teal for Research, lavender for grad-school dates; a hollow dot is a projected date. On a laptop the grid sits left and the list right; on a phone the list is under the grid. It gathers four things and copies none of them: Launchpad applications (each deadline, and each open task titled "Opens …" or "Applications open …" with a date; an application whose **Submit** task is ticked drops out), the grad-school dates in the data repo's `mail/schedule.json` (read only; tapping one shows it with its link), what you add with **+ Add** (`opps[]`: what, date, opens / is due / happens, for Research or Launchpad, Projected date, link, note, and **Watch a page for it**), and what the morning watcher found (`mail/found.json`). Rows say "opens" or "due", and carry small tags: *projected*, **watching**, **out Dec 7** (green, once found) and, for a deadline in the next 14 days, "in 9 days" (amber). Tap a row to edit it (yours), open its project (an application) or see it (a grad-school date). The two files are read from the data repo when Polaris starts, when the calendar opens, and at most every 30 minutes (`oppxLoad()`), kept in `polaris:opp-ext` for offline use. Only one thing reaches To-do itself: **one quiet line** under Note, Later and Calendar on a day something opens, a deadline is 3 days away or less, or the watcher found something in the last 3 days (hidden while focused); a tap opens the calendar on that day. Research's header shows its own next two (within 6 months) as a **Coming up** line, and Launchpad's overview a short **Coming up** list (its next three, within 4 months, plus a **Calendar** link); both open the calendar on To-do. Why: an opening you only learn about late is a missed application, and a month view shows clustering (three deadlines in one week) that a list hides; but the owner's own schedule stays out, so this is a place to look, not another thing that nags. **High priority** (8 Dec, the owner's request): a box in an entry's window (yours or the watcher's) puts a small star-gold ★ by its name and lists it first: on its day, in Research's and Launchpad's Coming up, and in To-do's line. Nothing else changes: no colour on the row, no count, no earlier reminder. With more starred entries than a Coming up list has room for, that list shows only starred ones; the calendar still has everything. Code: `= Calendar (opportunities)`: `oppAll()` (high priority first on its day), `oppPriFirst()`, `oppStar()`, `oppxGet()`, `oppxLoad()`, `calOpen()`, `calSync()`, `oppLineSync()`, `oppHeadHTML()` (in `renderThHead()`), `apComingHTML()` (in `apHomeHTML()`), `oppGoCal()`, `oppItem()`, `oppEdit()`, `calAct()`, `initCal()`; `opps` in `normalize()`; `oppxSig` in `thPageKey()`; the `.cal-*`, `.opp-*`, `.th-opps` and `.ap-coming` styles.

**Email notices and the watcher** (in the data repo, not here): a daily GitHub Action there emails before openings and deadlines. It reads Launchpad applications, the grad-school schedule and the calendar's own `opps` (openings and deadlines; events send nothing), and first checks every watched page: the morning its words appear, the find goes in `mail/found.json`, the calendar marks it **out**, and one email says so. A scheduled Claude task, the **opportunity watcher** (Monday, Wednesday and Friday mornings, outside Polaris), adds the rest: it searches for new opportunities and good conferences in the field and checks the tracked openings. Its scheduled runs couldn't write to the data repo (9 Dec), so it writes to a spreadsheet the owner keeps, shared view-only by link and holding public facts only (its address is in the data repo's README, never in this public repo). Each morning the Action first runs `mail/watcher_import.py`, which reads that sheet as CSV (no login, no secrets) and brings what's new into `data.json`: new entries (ids starting `opp-w-`), each added once, and one the owner deletes never comes back; newer dates on those and on the tracked entries, with one `Watcher <date>:` line at the end of the note (the rest of the note, the title and the high-priority star, which is the owner's, stay); and what's open now into `mail/found.json`. It keeps its state in `mail/watcher-imported.json` and a copy of the watcher's log in `mail/watcher-log.json`, and changes nothing else. Polaris itself didn't change for this: the import is an ordinary change to the board (rev + 1), merged on the next sync. The data repo's README has the details and the one-time email setup.

**Between Today and Later** (6 Dec): drag a quick task from Today onto the open Later list, or onto the **Later** word while it's closed, and it waits there; drag a Later item onto Today and it's on today's list. Project tasks stay with their project. Today's order, as you drag it, now survives a reload (`dayOrder` was missing from `normalize()`).

**Later**: the second quiet word under the add bar, next to Note, for things you need to do some day but not now (renew a document, back up the laptop, read that paper someday). It's the to-do version of a parking lot: no dates, no counts, no reminders, and nothing on Today or This week ever comes from it. Folded, it's just the word **Later** (hovering shows its top item); tap it to open the list in place. Type and press Enter to add (a pasted link becomes the item's link, and a pasted list makes one item per line). Each item has a box to tick (it stays as a faded star for 3 hours, like To-do; tap the star to bring it back), its link, and the **sun**, which moves it onto today's list as a quick task. Tap an item to rename it, change its link, **Do today** or **Delete**. Drag to reorder (hold to drag on phones); the top item is the one its tooltip shows. Esc folds it. It starts folded unless you left it open last time. Two ways in besides typing: the **Sort** window for tasks that waited offers **Later** for a quick task, and a quick task's window has **Later** next to Delete. The weekly review shows the list once a week, so things there come back into view without nagging. Why: a task that can wait still nags while it has nowhere to go; writing it down with a place for it lets your head let go of it (Masicampo & Baumeister 2011), and keeping it off Today keeps today's list short. Code: `laterSync()`, `laterOpen()`, `laterAdd()`, `laterToToday()`, `taskToLater()`, `openLaterItem()`, `initLater()`, the `later` branch in `applySort()`, `later` in `waitAct()`, `qt-later` in `openQuickTask()`, the `.lbar*` styles; `LATER_MAX`.

**Paste a list**: paste two or more lines (up to 40) into the To-do add bar and each line becomes its own task, with its date read the same way as typing. Bullets, checkboxes and numbering are dropped. It also works in the Later box (no dates there), the project window's task bar (dates read too), a task's steps box, the research task bar and the reading-card bar (titles only there, as when typing). One line pastes as usual.

**Weekly repeat** (5 Dec): end a quick task with **every fri** (any weekday, with an optional time: "problem set every fri 5pm"), or **weekly** / **every week** after a date ("lab report thu weekly"; on its own it means today's weekday). The chip says so ("Fri, Dec 11, 17:00 · every Friday"). It's for quick tasks only (no project, or Research): with a project picked in the add bar, or in a project's own task bar, "every fri" just means the next Friday. A pasted list repeats the same way, so a course's weekly items go in once. The row's line says "every Fri". Ticking it fades it as usual and adds the next one as its own task: the first day on that weekday after the one it was for, and not before today. Bringing a ticked one back takes that next one back too, if it hasn't been changed, and keeps its own day. In **Sort them**, a weekly task offers **Today**, **Tomorrow** and **Skip to** its next day (no Next week, Later or Let go, so the repeat isn't lost by accident). Its window has **Every week, on Friday** to turn the repeat on or off, and no Later button. Why: in the simulation, retyping weekly items was why most class deadlines never reached Polaris; a repeat set once more than doubled what Polaris caught in class-heavy weeks. Code: `rep` in `parseWhen()` ("every <day>", "weekly"), `DAY_NAMES`, `whenLabel()`, `repOk()` (only the To-do bar with no project or Research), `repNext()`, `quickDone()` (tick and bring back), `skip` in `waitAct()` and `openSortWaited()`, `#qt-rep` and `.qt-rep` in `openQuickTask()`, `rep` in `normalize()`.

**N: settle in before work**: press **N** (left of G) for deep space: a dark sky of stars drifting very slowly past, with a single space quote in the middle. It's for the minutes before a work session: no feeds, no switching, nothing to read but one line.

- **Deep space** (6 Dec): a starfield on a canvas behind the quote, in three depths that drift up and to the left at 0.8, 1.8 and 3.6 px a second (the near ones faster, so it feels like floating; the nearest cross a laptop screen in about six minutes). About one star per 2,200 px² of screen (at most 700), mostly white with a few blue-white and warm ones, a faint diagonal band of fainter stars like the Milky Way, a few brighter stars with a soft glow, and a faint blue haze above and purple-blue haze below. Each visit is a new patch of sky. Stars dim near the middle so the quote stays easy to read. Sideways drift only: a field rushing toward you (looming) sets off alarm, not calm (Schiff, Caviness & Gibson, *Science* 1962). No twinkle (stars in space don't), nothing blinks. It draws 25 frames a second and stops when N closes. With reduced motion turned on in the system, the stars stand still. `SKY_V`, `SKY_DIR`, `skyBuild()`, `skyDraw()`, `skyStart()`, `skyStop()`, `#calm-sky`, `.calm-sky`.
- **Arriving** (6 Dec): from black. The screen goes black first (0.35 s), so full screen starts unseen; then the stars come up out of the dark (3.2 s), then the quote (2.2 s, from 1.8 s), and the controls are ready from 3 s. It used to cross-fade straight from the page to the quote, with the page showing through. `.calm.is-lit` (added in `calmOpen()`, removed when N closes).

- **Quote**: 100 of them (`CALM_Q`, trimmed from 300 on 6 Dec to the ones about space, exploration, curiosity and perseverance). Each is credited to one name only, with no "attributed" or mission notes, as the owner chose; a few are popular attributions rather than verified ones. Entries with a third element `1` are the intro's pool (below). The quote is fixed for each clock hour (the same on every device) and walks through all 100 before any repeats (`calmQuote()` steps through them with a fixed stride). It doesn't change while the page is open.
- **Timer**: 10 minutes by default (the length used in the studies on brief meditation and quiet rest), or 5 when you're short on time; your last choice is remembered (`polaris:calm-min`). It shows minutes left, never ticking seconds, and a thin line along the bottom. When time is up, two soft tones play and **Begin** appears (Enter works too), with one optional line above it: **Your first step**. Whatever you write there becomes a quick task at the top of today's list (one concrete first step makes starting much likelier; Gollwitzer & Sheeran 2006). Leave it empty and Begin just closes the page. On a laptop the line has the cursor; on a phone it doesn't, so no keyboard pops up.
- **Keys** (6 Dec): Ctrl+Shift+N opens N and Ctrl+Shift+C opens Compass (Cmd on a Mac). Chrome and Safari keep Ctrl/Cmd+Shift+N for a private window and never pass it to a page, so there N opens from its button. Esc leaves N wherever the focus is, except inside the Spotify player, which keeps its own keys.
- **Leaving** (Begin, Leave or Esc) is gradual, about 2 seconds: the stars, quote, controls and player fade into the dark (1.1 s); at the darkest point the music stops and full screen ends, so the resize happens unseen; then the dark layer lifts (0.9 s) and you're back where you were. Spotify's player gives a page no volume control (its iFrame API has play, pause and seek, nothing for volume), so the music itself can't fade; it stops when the screen is darkest. With reduced motion turned on in the system, it closes at once. `calmClose()`, `CALM_FADE`, `CALM_LIFT`, the `.calm.is-leaving` and `.calm.is-gone` styles.
- **Stillness**: the controls (minutes left, 5 min / 10 min, Music, Leave) and the cursor fade after 3 seconds and come back when you move or tap. On a laptop the page goes full screen; on a phone it keeps the screen awake. Nothing moves but the slow drift of the stars and the fades. Esc leaves.
- **Music**: the "destimulate" playlist (a public Spotify playlist, `CALM_PLAYLIST`). Nothing contacts Spotify until you press **Music**; then Spotify's player appears in a sandboxed frame (another origin, so it can't read Polaris's storage or token), with **Open in Spotify** next to Leave. Spotify doesn't let a web page shuffle a playlist or autoplay one: press play in the player, or open it in Spotify and turn shuffle on there once (Spotify remembers it). Closing the page stops the music.
- Use it after reading too: ten minutes of quiet rest right after learning something helps you remember it a week later (Dewar et al. 2012).
- Code: `calmOpen()`, `calmClose()`, `calmStart()`, `calmTick()`, `calmDone()`, `calmBegin()`, `calmChime()`, `calmMusic()`, `calmWake()`, `calmStill()`, the `sky*` functions and the `.calm*` styles.

**The intro** (6 Dec; every 4 hours and about 15 s since 7 Dec; North Star line on top and a living sky since 7 Dec, last): the first time Polaris opens in each 4-hour block of the day (midnight, 4, 8, noon, 4 pm and 8 pm, device time; about four times on a normal day), it starts with deep space. The screen is black, then N's drifting stars come up (2.4 s) with a soft **nebula** glowing up in one corner (3.2 s; blue, violet and teal glows with a touch of rose and faint dark dust lanes, drawn once per visit and drifting with the farthest stars), so the words stay on dark sky. The white star appears with a soft halo that blooms once and settles (from 0.5 s) and turns very slowly. Then the **North Star line**, large (Unbounded, 23 to 36 px, with one soft light behind it), rises word by word (from 1.3 s, 0.12 s apart); a short line of light, then the quote, small and in serif, under it (from 3.4 s, its credit from 4 s). One **shooting star** crosses high up at 1.7 s, moving away from the middle, before the quote arrives (motion that starts in view pulls the eye: Abrams & Christ, *Psychological Science* 2003). **Two satellites** cross together near the top or bottom edge, away from the words (from 2.4 s, over 14 s): steady points, no trails. Nothing blinks. With no North Star line the quote shows alone and large, as before. It stays for about 17 s (19 s for a quote over 110 characters), so everything is on screen together for about 11.5 s, then fades by itself; a tap, a click or any key skips it at once (Ctrl/Cmd combinations still work). **A tap on the name Polaris** in the header plays it again whenever you like, with the same quote as this block (not while N or the intro is already open). Coming back to an open Polaris counts as opening it (`visibilitychange`), so an app left open shows it once in each new block. It never shows on top of N, and never by itself under automated tests (`navigator.webdriver`), so the test scripts aren't blocked. The quote is one of the `CALM_Q` entries marked `1` (22 of them), chosen by the block, so each block of a day differs. The North Star line comes from the board, so no personal text is in the code. With reduced motion turned on, nothing moves: the nebula, the star, the line and the quote show still for 15 s (17 s for a long quote), with no shooting star or satellites, and it closes at once. N's sky is unchanged: the extras are drawn only on the intro's canvas. Code: `INTRO_KEY` (`polaris:intro`, the last block shown, per browser), `INTRO_H` (4, the block length in hours), `introSlot()`, `introQuote()`, `introMaybe()` (called at the end of `start()` and on `visibilitychange`), `introOpen()` (builds the word spans and calls `skyStart(canvas, true)`), `introClose()`, `#btn-intro` (the name, wired in `start()`), the `.intro*` and `.title-btn` styles; the sky: `skyStart(cv, fx)`, `sky.fx` (null for N), `skyFx()` (the nebula canvas, `SKY_NEB_M` margin, and the satellite and shooting-star paths), `skyNebula()`, `skyMovers()`; `skyFrame()` runs at full frame rate while `sky.fx` is set.

**The bumblebee line**: a quiet quote at the end of every tab (“Aerodynamically, the bumblebee shouldn’t be able to fly…”). On a hard day, meaning something is overdue, or a final deadline is within 3 days, it moves to the top of To-do, just under the add bar. It has no box and no buttons, on purpose.

**Hard days start with one thing** (8 Dec, later, the owner's request after the hard-day simulation): on the same days the bumblebee line moves up, Today shows only today's final deadlines and the first task in your order (drag to choose it), then one quiet line, **The rest of today**, which shows everything as on any other day until Polaris opens again. The Today and This week counts and the Weekly review word hide on hard days. A place you tap, or **Show all**, shows everything too. Nothing is moved and there's no mode: the next normal day looks as before. Why: one concrete next step makes starting much likelier (Gollwitzer & Sheeran 2006), and on a low day people put off whatever feels bad to feel better now (Sirois & Pychyl 2013), so the first screen should ask for one step, not a choice among twenty. In the 8 Dec panel of 1,000 you-like people it was the change that kept the most through hard stretches, provided long lists keep you away on hard days. Code: `hard` and `one` in `renderTodo()`, `ui.todayAll`, the `td-rest` action, `.td-rest`. The bee is star gold (`#f0c46c`, the only gold in the theme) at full strength while the words stay quiet, and the credit reads **in the doors of NASA**, in bold, as the owner chose (there's no record of NASA saying it; it's a motivational line, not a citation).

**Week view** (the old Timeline; open it from To-do's Projects section or at `#timeline`): one week around today (Earlier, Today, Later). Each project is a line, and each update is a dot (a check mark when it came from ticking a task). Deadlines show as flags, dated tasks as diamonds, and ended projects stop at a red ✕ and leave the board 7 days later. The Parking lot is a divider; drag a project below it to park it. Tap a lane to log a day, and tap a dot to see or edit that day.

**Project page** (`#project`; opened from the week view, To-do, Launchpad, reminders or the Library, wherever a project used to open its window): laid out like Research, because that layout is familiar and calm. The header has **← back** (to the tab you came from), the project's colour dot, name, area, due date and days left, the **Left off** line, **Edit**, **Park**, **End** (or Reopen and Delete now once ended), and the progress bar with pace and scoring. On the left: **Tasks** (done/total), **Files & links**, **Activity**, then the project's notes, grouped as **Project notes** and one group per task (tap a group's name to fold it), with **+ Paste a chat**, **+ Note** and a search of this project's notes above. On the right, the page you picked:
- **Tasks**: the add bar (a date can be typed in, as before; on phones there's no separate date box, since typing "dec 10" does it, and a pasted list makes one task per line), then each task as a **card**, like a reading card. Closed, it shows its name, due date, Next, "doing" or "waiting" in the line under it (no status pill on every row; the status is set in the open card), its steps (tick them right there), its link and the sun (do today; it shows on hover, and always on touch screens and once it's on today's list). Tap the name to open it in place: **Name**, **Status** (To do · Doing · Waiting · Done), **Exact rule** (application projects, or once one is set), **Due**, **Time**, **Points** (application and class projects), **Link** (with Open ↗), **Steps** (tick, remove, add; paste a list for several), **Notes** (numbered, with their first words; **+ Note** asks for the main idea and opens the new note big) and **Delete** (its notes stay, under Project notes). Everything saves as you leave each box. **Time zone and more…** opens the old task window for a time in another time zone. Drag a closed card by its name to reorder. Finished tasks sit in **Archive** at the bottom, faded.
- **Files & links** and **Activity**: the same as before, each on its own page. Activity's "About" picks a task.
- **A note** opens big, with exactly the Research editor: title and text edited in place, follow-ups (**+ Add more**), files, highlights, Raw text, Copy as Markdown or LaTeX, Download .md and the outline. Its header shows **← the task** it belongs to (back to the open card) and a **Belongs to** picker to move it to another task or to the whole project. There's no Important pen, Park or Move to To-do note here, so project notes stay out of Research's Important page and notebook (and Look back).
- The project's old notes (which went into Activity as "Notes: …") became its first note, called **Notes**, the first time this version opened (`pjMoveOldNotes()` in `normalize()`, id `pn<projectId>`).
- Deleting a project also deletes its notes and their files. On phones the page opens on Tasks; **←** goes to the list and header.
Code: `hubParts()`, `pjCardBody()`, `pjField()`, `pjNoteRows()`, `pjPicker()`, `renderPjList()`, `pjPageHTML()`, `pjHeadHTML()`, `openHub()`, `closeHub()`, `isPjPage()`, `isRsPage()`; the project space in `thSpace()`, `thCurrent()`, `thOpen()`, `renderThesis()`, `renderThHead()`, `renderThList()`, `renderThPage()`, `thChatHTML()` and `apMark()`; the project handlers sit on `#view-thesis` and only act while `thSpace() === 'project'`; `.pj-*` styles. Application projects can show an exact rule per task. Application and class projects can show points per task and a scoring bar.

**Compass** (C in the header; a guide, not a work log): the North Star line, then "Always" rules as big cards, then the stages in order. The Journal that used to live here was removed on 4 Dec, with its saved entries.

- **North Star**: one quiet line at the top, with the white star: where all of this is going, in your words. No box, no date, no progress bar. Tap it to change it (**Clear** removes it); with none set, a small **Your North Star** link offers one. Why: keeping the big "why" in sight helps a long-term goal win over short-term pulls (Fujita et al. 2006). It's stored as the first mission goal, a field every version already keeps. Code: `northStar()`, `openNorthStar()`, `NORTH_ICO`, `cp-north` in `initCompass()`, the `.cp-north*` styles.
 Tap a card to edit it.


**Research**

- **Header**: the research title and question and the 7 stages (tap one to view it; **Next stage →** or "Make this the current stage"). There is no research project: what you do in a stage lives in its tool (Reading cards, Proposal sections, Method chain, Results log, Chapters, Defense prep), whose count shows on its pin in the notebook. Notes aren't linked to projects. On the current stage, the line beside Next stage shows **one** paper: **Reading now** (the first card marked Reading) or else **Next to read** (the first To read card, in the order the reading list shows them: group by group, then cards without a group). Tap it to open the card. Nothing shows once everything is read.
- **Your constellation** (top right of the header; under the title on phones): every paper you've read is a star, gathered by reading group, with faint lines joining the stars of a group. A paper with a takeaway shines a little brighter. A star's place comes from its card's id, so the sky only grows and never reshuffles. Tap a star (or Tab to it and press Enter) to open its card; hover for the title and takeaway. When you mark a paper Read its star rises in with a short glow (none with reduced motion). The sky itself carries no number: progress shows here as something growing (the read/total counts live on the reading list, below). The sky is hidden until the first paper is read. Code: `thSkyHTML()`, `thHash()`, the `.th-sky` and `.sky-*` styles.
- **Look back** (bottom of the header): once a day one older note, Important line or reading-card takeaway comes back, preferably from about 3 days, 1 week, 2 weeks, 1 month, 2 or 3 months, half a year or a year ago, otherwise anything at least 3 days old. **Open** or **Dismiss** puts it away until tomorrow, and the same item doesn't come back within 30 days. It's picked per browser, so two devices can show different ones. A reading-card takeaway, or an Important line marked on a page, comes back as a question first ("Card title · what was the one thing to remember?", or "Page title · what did you mark as important?"): think of it, tap, and the answer shows with **Open**. Trying to recall it does more for memory than reading it again (Roediger & Karpicke 2006). Notes and Important lines written straight onto the Important page show as before.
- **Notebook** (left): + Paste a chat (it splits "You said / Claude said" into turns), + Note, and search: every word, in any order, anywhere in a note's title, text, file names or comments; accents don't matter ("garcia" finds García). While you search, **Reading cards** (title, authors, venue, year, cite key, DOI, takeaway, focus) and **Important** lines show as groups of their own; tap a card to open it (8 Dec). Launchpad and project notes use the same matching in their own search. Code: `thHit()`, `thHay()`, `thCardHay()`, `thWords()`, `thFold()` (each note is lowercased once per board change, so typing in search stays quick), the `th-card-go` action. There are pins for Important, the current stage's tool page, Sims and the Research canvas. Pages are grouped by stage, plus a Parking lot. Every group starts folded, including the current stage's; tap a group to open or fold it. Searching opens the groups that match.
- **Arranging the notebook**: drag any note up or down within its section to place it (on a phone, hold it for a moment, then drag; a quick swipe still scrolls). Notes titled **`Group: the name`** gather under their group when two or more in the same section share it: the group's name sits above them, each shows just the part after the colon (the full title is in its tooltip), and dragging the group's name moves the whole group. Notes inside a group can be reordered too; a note leaves or joins a group only by renaming it. It needs a space after the colon, so "10:30 call" or a pasted link never makes a group, and the group's name is matched without caring about capitals. A single note with a group name stays a plain note until a second one joins it. Notes you haven't placed yet (new ones) appear at the top of their section, newest first; a note moved to another stage starts at the top there. The order is saved with the board (`ord` on each page), so every device shows the same. While searching, the list is flat and can't be dragged. Code: `thInSec()`, `thNbKey()`, `thNbOrder()`, `thNbSort()` (called from `applySort()` for the `nb:` and `nbg:` lists), the `.th-sec-list` and `.th-ngrp*` styles. Devices still on an older version drop `ord` from notebook pages when they save, so reload Polaris once on each device.
- **Habits pin**: a Research note titled **Habits** (capitals don't matter) gets its own pin under Important, so it is one tap away in every stage. It stays an ordinary note: edit it like any other; rename it, park it or delete it and the pin goes. It isn't listed a second time in its section, and a search still finds it. Nothing new is saved, so a device on an older version simply lists it with the other notes. Code: `thHabitsPage()`, `HABIT_ICO`, the pin in `renderThList()`.
- **Files on notes and chats**: the paperclip next to **+ Add more** attaches files (up to 25 MB each, 12 per page). You can also drop files on the page, or paste a picture or file while writing (pasted text stays text). Files show as small chips under the title; the × appears on hover (always on touch screens) and removes the file from the data repo too. Deleting a page, or the reading card a note belongs to, removes its files. Search finds file names. Files need GitHub, like a card's.
- **Follow-ups**: **+ Add more** on a note adds a follow-up instead of running into the text above. Each follow-up sits below a dashed line with its date ("Follow-up · Mon, Nov 30") and is edited on its own. On a chat, a note added the same way becomes a follow-up too; pasted chat turns join as before. In **Raw text**, each follow-up starts with a `Follow-up, YYYY-MM-DD:` line, which keeps them apart when you save.
- **Space in notes**: blank lines are kept. One blank line separates paragraphs as usual; each extra one (Enter twice, or more blank lines when writing) stays as an empty line, up to 8 in a row. Chat answers keep the usual Markdown spacing.
- **Page** (right): edit text and title in place. An edited block is turned back into Markdown and saved after a short pause, and redrawn when you leave it. Select text to get the pen bar: Important, **Done** (green, with a check: for ticking off a reading list; tap it again on a done item to undo), yellow or red highlight, yellow or red text, strike, ghost and clear. Done, yellow and red share one layer, so a new colour replaces the old one there. Math is drawn with KaTeX when it can load; otherwise the TeX stays as text.
- **Header and notebook, calmer** (4 Dec): the Research header has its own **Left off** line under the title. On phones (4 Dec, later: the owner found the phone header messy) the seven stage dots are equal, carry no names and fit without sideways scrolling; one line under them names the stage you're viewing, with **Next stage →** (or **Make this the current stage**) on the right, and **Next to read** follows below a dashed line. Left off sits under its label there, so its hint fits; the title is 18 px; the notebook's + buttons are 36 px tall. Code: `th-plan-sn` (the stage name, phones only) and `is-bare` (a plan with nothing else, hidden on laptops) in `renderThHead()`; the phone rules next to `.rs-today`. **+ Paste a chat** and **+ Note** are both quiet buttons, and the pins carry no counts except Important. When Today's open place is a project, the notebook shows one dashed line at the top, "Working on <project> · its notes →", so a work note goes where it belongs instead of into Research (`th-here`).
- **Stage tool pages**: Topic candidates (umbrellas, candidates and idea checks), Proposal sections and feedback, Reading cards, Method chain, Results log, Chapters and feedback, and Defense prep and questions.
- **Reading cards** (literature stage): no limit: the list is a reading archive that grows (4 Dec; the old 20-card cap hid the add box once the archive passed it). Its add box (with the group picker; a pasted DOI or arXiv link works there too) sits **at the top**, above the groups, since 5 Dec: under the list it had sunk 1,600 px down on a phone with a few dozen cards. The new card still goes at the end of its group, and a short note says where ("Added to <group>"). A pasted link with no DOI or arXiv ID in it (IEEE Xplore, ScienceDirect, NTRS, OpenReview and so on) keeps the link on the card and takes a readable title from it ("ieeexplore.ieee.org / 10012345"), until you give it the paper's title. A paper that's already on a card (the same DOI or arXiv ID, the same link, or the same words) isn't added twice: "Already in your list", and that card opens (8 Dec; `thPaperDup()`). Long titles wrap. Code: `addBox` and `L.archive` in `thToolHTML()`, `.th-add.is-top`, the `thToast()` call in the `th-card-add` submit. Each group header shows how many of its cards are read, like `2/3` (the owner's choice, 8 Dec; it reverses the 4 Dec "no counts" rule for this list), and turns green once all are read; the Reading cards pin in the notebook shows the same for the whole list. There's still no progress bar. The group holding the next card to read opens by itself. A group's rename and delete show on hover. Other groups start folded and cards can be dragged between groups. Each card has a status (**To read**, **Reading** or **Read**), a **Focus** line (how to read it: skim or full read, and which sections; 8 Dec, the owner's request), a one-line **Takeaway**, and under the title of a closed card it shows the Focus until the card is read, then the Takeaway; the Focus also shows under **Next to read**, its **Reference**, **+ File** (links and uploads to the private repo), **+ Note** (several notes, each with a main idea; drag to reorder; pin up to 2) and **+ Sim**. Marking a card Read puts you straight in its Takeaway, which asks "What's the one thing to remember?" (if it's still empty). Writing it in your own words is what makes a paper stick.
- **Paper library** (on each reading card, no Zotero needed): paste a DOI, a doi.org or publisher link with a DOI in it, an arXiv link or an arXiv ID (like `2401.01234`) into **Reference** and tap **Look up**. Polaris asks Crossref first (most journal and conference papers) and DataCite if Crossref doesn't know it (arXiv, theses, datasets, Zenodo); arXiv goes straight to DataCite (`10.48550/arXiv.<id>`). It fills in authors, year, venue, volume, number, pages, publisher and DOI, makes a cite key like `garcia2021angles` (first author, year, first real word of the title), and keeps your card's own title unless the card was named with the DOI itself. Pasting a DOI or arXiv link into the **add box** makes the card and fills it in the same way. If the lookup fails, the card stays (open) with a calm note: no record found, no connection, or not a DOI; **or fill it in yourself** opens the same form by hand. With the box empty the button says **Find by title**: Polaris asks Crossref for the record closest to the card's title (`query.bibliographic`, one result) and shows it as "Found: …" with **Use it** or **Not it**; nothing is filled until you say yes, and your title stays (8 Dec; `thRefByTitle()`, `ui.thRefPick`, the `th-ref-use` and `th-ref-no` actions). Closed cards show "Smith et al. 2020" after the title. **Cite** shows `\cite{key}`, `[@key]` and the BibTeX entry, each with Copy. **Edit** changes any detail or the key; a new key follows into every note and Journal entry that used the old one, and a key another card has is refused. **Remove details** clears the reference (the card stays). **Export .bib** (reading list header, once a card has a reference) downloads `references.bib` with every card that has one, for LaTeX or Overleaf. BibTeX notes: pages get `--`, words with two capitals keep their case in braces (`{DNA}`), arXiv papers are `@misc` with `eprint` and `archivePrefix = {arXiv}`, and `url` is only added when there's no DOI. Math symbols, Greek letters and small sub- and superscripts are written as LaTeX (`H{$\infty$}`, `{$\mu$}`, `{$\Delta$}v`, `{$-$}`), because pdfLaTeX, Overleaf's default, stops on them; accents stay as they are (8 Dec; `TEX_SYM`, `texSym()`, also used by Copy as LaTeX). The lookups go straight from your browser to `api.crossref.org` and `api.datacite.org` (both free and open to web pages) and send only the DOI. Code: `thRefParse()`, `thRefLookup()`, `thFromCrossref()`, `thFromDataCite()`, `thRefFetch()`, `thRefKey()`, `thBib()`, `openCite()`, `openRefEdit()`, `thRefHTML()`, `thRefRename()`.
- **Citations in notes**: write `[@key]`, `[@a; @b]` (Pandoc style) or `\cite{a,b}` (also `\citep`, `\citet`, `\parencite`, `\textcite`, `\autocite`) in any note or chat. They show as small links ("Smith 2020"); one whose key no card has shows the key with a dashed border. Tap one to open its card. Each card lists the notes that cite it under **Mentioned in**. What you typed is saved exactly as written: the chip turns back into its source when the block is saved (`.md-cite` with `data-cite` in `mdNode()`). Code: `CITE_MD`, `CITE_TEX`, `citeChip()` (called in `mdInline()`), `thCiteIndex()`, `thMentions()`, `thGoCard()`.
- **Writing help**: a page's ⋯ menu has **Copy as Markdown** (the page as written), **Copy as LaTeX** (headings become `\section`/`\subsection`/`\subsubsection`, lists `itemize`/`enumerate` (nested too), quotes `quote`, code `verbatim`, tables `tabular`, links `\href`/`\url`, bold and italics `\textbf`/`\emph`, math kept as it is, special characters escaped, and `[@key]` becomes `\cite{key}`: paste it into Overleaf next to your `references.bib`) and **Download .md** (named after the page, with its title as the first heading). Chats come out with "You said / Claude said" lines. A note with 3 or more headings gets a folded **Outline** above the text; tap a heading to jump to it. Code: `thPageMd()`, `mdToTex()`, `texInline()`, `texList()`, the `th-copy-*`/`th-dl-md` actions, `.th-outline`.
- **Comments** (6 Dec), the way Google Docs does them: select text in a note, then the speech-bubble pen (or Ctrl+Alt+M) and write; Ctrl+Enter posts, Esc cancels. The text gets a soft gold wash and its card sits in the margin beside it on wide screens (1200 px and up), or in a list under the note on narrower ones. Click the text or the card to open it: reply, edit or delete each message, ✓ to resolve (card and wash go away), **Resolved (n)** to see them again and **Reopen**. Deleting the first message deletes the thread. The eraser pen never cuts a comment.
- **Sims**: a sim is a name plus a file. HTML sims open in a new tab inside a sealed frame. Python sims (`.py` plus data files) run in a Pyodide worker inside a hidden sandboxed frame. The first run downloads about 12 MB, plus 10 to 15 MB more for numpy and matplotlib, and plots can be kept as files. The Sims library groups sims under their reading card.

**Launchpad** (a quiet tab like Compass: no reminders or quick add; the hash is still `#apply`)

- It reuses the Research notebook: the same box (`#view-thesis`) shows the Launchpad "space" (`apply`) when the hash is `#apply`. `thSpace()` says which space is showing; `thCurrent()`, `thOpen()`, the list, the header and the page all follow it. Research never lists, searches or looks back at Launchpad notes, and Launchpad never shows research notes.
- **To-do** (top of the overview): Launchpad's own short list, **three open tasks at most, strictly**. Type and press Enter to add; once three are open the add box disappears, and bringing a finished one back is refused ("Three at a time. Finish one first.") until a slot frees up. Tick a task to finish it: it leaves the list and sits folded under **Done** (closed at start) as a faded star for 3 hours, like To-do. Tap a task to rename or delete it. These tasks never appear on the To-do tab. `AP_TODO_MAX = 3`, `apTodoHTML()`, `apTodoEdit()`, the `ap-todo-*` actions and the `ap-todo-add` form.
- **Overview** page (`th:apply`): **Documents** (SOP, CV and so on), each with a status (Drafting → In review → Final, tap to move it along), a link to its Google Doc, and its notes. **Applications** are the projects in the Application area, so their deadlines still reach To-do and the week view; each shows its deadline and its tasks as a checklist you can tick. **+ Application** (and **+ New project** while on Launchpad) opens the usual project window with the area set and an optional starting checklist: Statement of purpose, CV, Letters of recommendation, Transcripts, Test scores, Application fee, Submit. **Recommenders**: name, role, a note, and a status (Not asked → Asked → Agreed → Letters in); asking records the date, and after 2 weeks without letters in it suggests a kind nudge.
- **References** on each document: the samples and templates you're basing it on, as links or files (**+ Reference**). They fold into one **References** line with the count, so the card stays small; tap it to open or fold the list. An upload in progress shows on that line. Files go to the data repo like a card's. Removing one, or deleting the document, removes its files from the repo too.
- **Notes**: the same editor as Research (highlights, Done, follow-ups, files, kept spacing), filed under a document or under Other notes. In the left list every group starts folded; tap one to open or fold it (any number can be open, and all can be closed). Opening a note leaves the groups as they are; searching shows every match. The page header picks the document. The Important pen is hidden here, and notes can't be parked or linked to the research project. Deleting a document keeps its notes (they move to Other notes) and never touches the Google Doc.
- The header is just the title, and the sections have no explanations under them (empty ones show only their heading and + button).
- No background drawing: the overview is just the three sections.

**Library**: tables of projects (row actions like Edit and Delete show on hover; Delete is grey until you point at it) (including archived ones), all files and links, and updates. The updates table shows the latest 300 with a "Show all" button; search always looks through all of them.

**Weekly review**: what got done last week (one line since 5 Dec: the number of updates and up to two finished tasks), what's stuck, picking this week's 3 tasks for Doing (each project folds to its name until tapped; one with a pick opens by itself), and one look at **Later** (folded until tapped; the first 10 open items, no count): tick any for this week and **Done** moves them onto today's list as quick tasks. On 5 Dec it went from 15 controls and 189 words to 10 and 92 on the owner's board; its word next to Note now stays every day until the week's review is done. Since 4 Dec it also holds what used to be To-do's reminder cards: tasks waiting a week or more ("waiting since …", with **Done** and **Later** links), overdue ones ("was due …"), projects gone quiet with something due soon, and, when more than three projects are in orbit, a line with **Park one**. The close button says **Not now**, so it isn't confused with the Later list. Code: `later`, `lpicks` and `rv-later` in `openReview()`; `fin` (the one line) and the `.rv-fold` details.

---

## 6. Saving and sync

**When things are saved**

- Every change runs `commit()`. The browser copy (`kepler:v1`) is written 300 ms after the last change, and again just before each GitHub save (without GitHub, it's written right away). It is also written immediately when the page is hidden or closed.
- GitHub gets one commit 1.5 s after the last change. The file is pretty-printed `data.json`, with a commit message like "Polaris: 3 projects, 5 updates".
- When the page is hidden, Polaris saves at once. When it becomes visible again, it pulls from GitHub. When the connection comes back, it saves anything waiting. After a network error or a GitHub outage it retries every minute.

**How this browser and GitHub stay in step**

```mermaid
flowchart TD
  A["Read data.json from GitHub"] --> B{"Same GitHub version as<br/>this browser's last sync?"}
  B -- "yes" --> C{"Changed here since?"}
  C -- "no" --> D["Already in step"]
  C -- "yes" --> E["Send this board"]
  B -- "no" --> F{"Changed here since?"}
  F -- "no" --> G["Take GitHub's board"]
  F -- "yes" --> H["Merge both against the last shared version,<br/>keep a copy, show a notice, send the result"]
```

- The sync record (`kepler:v1:sync`) stores the sha of the GitHub file this browser last matched, and the revision at that moment. It's written to storage only while this browser's copy (`kepler:v1`) is up to date, so the two always describe the same board: when storage is full and the copy can't be updated, the record stays with the copy (`localFull` in `syncSave()`). A missing or unreadable copy forgets the record (`forgetSync()` in `loadLocal()`), so the next sync is a first sync and takes GitHub's board. A copy older than its record is never sent: GitHub's board is taken (`state.rev < rec.rev` in `ghReconcile()`). Before 8 Dec each of these sent this browser's empty or older board up and undid newer work.
- **Merging** fetches the shared version from GitHub's history (`git/blobs/<sha>`) and merges three ways with `merge3()`. Lists of things with ids (projects, tasks, updates, pages, cards and so on) merge item by item. Something added on either side is kept. Something deleted on one side is deleted, unless the other side changed it. When both sides changed the same value, **this device's version wins**, except for text: the To-do note and a note's text are merged line by line (this device's text, plus the lines only the other device wrote, each after the line it followed there), and a note's blocks line up by place, so a follow-up added on each device keeps both (8 Dec; `mergeLines()`, `mergeBlocks()`; before, one device's whole note replaced the other's). Before applying a merge, the pre-merge board is saved to `polaris:backup`, and a notice offers to download it.
- **First sync** in a browser (no record yet): if GitHub's board is the same, nothing happens. If GitHub's revision is higher, Polaris takes it and keeps this browser's copy. Otherwise this browser's board is sent and GitHub's copy is kept. A notice explains which happened.
- **Connecting** a browser that already has its own different board asks which board to keep. The other one is kept as a copy.
- **A save that GitHub rejects as out of date** (409 or 422) re-reads the file and goes through the same steps, up to 3 times.

**What the status line shows**

| Status line | Meaning |
|---|---|
| (nothing) and a green G | Synced |
| **Offline · saved on this device** (plum) | No connection, or GitHub can't be reached. Changes are kept and sent later. |
| **Not synced · Fix** (red) | GitHub refused: an expired or mistyped token, a missing permission, or the repo or file was renamed. **Fix** opens the GitHub window with the reason. |
| (nothing) and a grey G | GitHub isn't set up: the board is saved in this browser only |

**Files and sims**

- Uploads go one at a time through the Contents API: 25 MB at most per file and 12 links or files per card. Uploading a file with the same name replaces the old file and deletes it from the repo.
- Files open in a new tab. PDFs, images, text, audio and video open as normal, and their memory is freed when that tab closes. HTML, SVG and XML open in a sealed frame. Other types download.
- GitHub limits (from GitHub's documentation): reading a file of 1 to 100 MB needs the "object" or "raw" media type, and files over 100 MB aren't supported. Polaris reads `data.json` with the object type and falls back to `git/blobs` above 1 MB. Files are read with the raw type.

**The GitHub token**

- Use a fine-grained personal access token for the data repo only, with **Contents: Read and write**.
- It is stored in this browser's localStorage, under `kepler:github`. Sims and uploaded HTML can't read it because they run sealed off.
- It can expire. When it does, the status line shows **Not synced · Fix** and changes wait safely in the browser (section 9 explains how to renew it).
- **End date and warning**: the GitHub window has an optional **Token expires** date, saved per browser as `exp` in `kepler:github`. From 7 days before, a reminder says how many days are left and offers **Renew**, which opens the GitHub window with the steps. Pasting a new token clears the old date so you can enter the new one. If the token still works after its date, the date was wrong and is dropped (`ghSeenExp()`).
- GitHub also sends the end date in a `github-authentication-token-expiration` response header. Browsers can only read response headers that GitHub lists in `Access-Control-Expose-Headers`, and that one isn't listed, so in practice the date comes from the window. Polaris still reads the header, so it fills the date in by itself if GitHub ever exposes it.

**The offline helper (`sw.js`, cache `polaris-v3`)**

- The app loads network first. The saved copy is used only when offline, or when the network takes more than 4 s. The page is always fetched with `cache: 'no-cache'`, so the browser asks GitHub whether it changed (a tiny "not modified" reply when it didn't). Why (4 Dec): GitHub Pages lets browsers keep the page for 10 minutes (`max-age=600`), and the old navigation preload went through that cache, so an update could stay hidden for up to 10 minutes after it was live. Navigation preload is turned off for the same reason.
- One saved copy per file is stored, never one per query string. Fonts use a cached copy, refreshed in the background.
- Requests to GitHub, Google and CDNs are never cached by the helper. KaTeX and Pyodide stay in the normal browser cache after first use.
- If you change `sw.js`, bump `CACHE` (for example to `polaris-v3`). Old caches are deleted when the new worker starts.

**External code**

| What | When it loads | Pinned |
|---|---|---|
| Google Fonts (Unbounded, Geist, Geist Mono) | Every load (cached) | No |
| KaTeX 0.16.11 from jsDelivr | First page with math | Yes, with SRI hashes |
| Pyodide 314.0.8 from jsDelivr | First Python sim run, in a worker | Version-pinned |

---

## 7. Performance

These numbers come from desktop Chrome on a test machine. A phone is about 3 to 5 times slower. "35x data" is a generated 2.4 MB board: 33 projects, 2,000 updates, 300 quick tasks, 300 notebook pages and 500 journal entries.

| Measure | Real board (69 KB) before → after | 35x data (2.4 MB) before → after |
|---|---|---|
| First paint | about 265 ms → about 280 ms (same within noise) | about 390 ms → about 400 to 450 ms |
| Redraw a tab | 0.6 to 1.2 ms → 0.5 to 0.8 ms | 4 to 32 ms → 1.6 to 10.6 ms |
| One change (commit) | 2.3 to 4.5 ms → 0.5 to 1.1 ms | about 50 ms → 3 to 11 ms |
| Painting while scrolling for 2 s | 1,867 ms → 38 ms | 2,110 ms → 54 ms |
| Opening the biggest page | 8.5 ms → about 12 ms (noise) | 28 ms → 23 ms |

After Next time, Look back, takeaways, paste-a-list, the token warning and the bumblebee line were added (same day), one change at 35x data still takes 3 to 10 ms. Look back picks its item once a day: about 5 ms at the limits (3000 pages and 3000 Important lines), then about 0.01 ms per redraw.

**What changed**

- The starfield moved from a `background-attachment: fixed` body background, which repaints the whole screen on every scroll frame, to a fixed `body::before` layer.
- The browser copy is no longer serialized twice on every change. It's written once per burst of changes.
- The notebook list's size warning reuses the size from the last save, instead of serializing the whole board on each redraw.
- The last-tab setting is written only when the tab changes.
- The Library updates table shows 300 rows until you ask for all.

**Budgets**

- One change: under 16 ms at today's size, and under 50 ms at 2 MB.
- Redrawing a tab: under 16 ms.
- `index.html`: under about 700 KB raw (200 KB gzipped). It's 783 KB and 217 KB now (8 Dec, later: the sync, search, paper, date, merge and LaTeX fixes added about 13 KB, and hard days about 3 KB). It was 766 KB and 211 KB earlier on 8 Dec (the star-chart rings add about 3 KB). It was 729 KB and 202 KB on 5 Dec ( weekly repeats, the shorter review, the reading-card add box and phone tap areas added about 6 KB to the 724 KB left after the 4 Dec removals). On 4 Dec the Later list, North Star and review glance had added about 16 KB. It was 711 KB and 196 KB on 3 Dec: the paper library, reading flow, writing help and constellation added about 40 KB, and removing the old Claude-viewer code (`HEAD`, `buildDocument()`, the artifact save path) and serving the touch icon from `icon-192.png` gave about 30 KB back. The 300 quotes are about 32 KB, and the favicon inside the file about 4 KB.
- Board size: the notebook warns at 3.5 MB. Browser storage holds about 5 MB per site. Above that, the offline copy stops updating and a notice says so, but GitHub sync still works.

**Rules that keep it fast**

- Never call `JSON.stringify(state)` in a render path. Use `lastJsonSize`, which `cacheLocal()` keeps up to date.
- Load heavy things on first use: KaTeX on the first page with math, Pyodide on the first Python run.
- Avoid fixed backgrounds, big blurs and shadows on things that scroll. Cap long tables.
- Keep render work close to linear in data size. The Timeline scans updates once per project, which is fine for hundreds of projects.

---

## 8. Health check, Nov 2026

**What was checked**: the whole file was read line by line and linted. It ran on the owner's real board in every tab and page, at laptop and phone size. Other checks:

- Every saved field survives a load and save, and loading twice gives the same result.
- Edited Markdown converts back to the same text. The only change is table separators written as `| --- |`.
- Bad or failing conditions were simulated: a damaged browser copy, a full browser, offline, an expired token, GitHub's rate limit, a 1.6 MB `data.json`, two devices changing the board at once, and a save landing on a newer file.
- 2,000 random two-device merges came out right.
- The offline helper was tested offline and on a slow network.
- All 41 earlier test scripts had the same results before and after. The ones that fail target screens or features that have since changed.

**Fixed**

| Severity | Problem | Fix |
|---|---|---|
| High | An HTML, SVG or XML file attached to a card opened as a Polaris-origin page, where its scripts could read the GitHub token | These types now open in a sealed sandbox; SVG has scripts off and XML shows as text |
| High | Two devices changing the board, or a change in the first seconds after opening, silently overwrote one side's work | A sync record plus a three-way merge, a kept copy and a notice |
| High | Once `data.json` passed 1 MB, GitHub would refuse the read and sync would stop | Reads use the object media type, with the `git/blobs` fallback |
| High | Sync failures were nearly invisible (only the small G badge turned grey) | The status line shows "Offline" or "Not synced · Fix"; rate limits get their own message and retries are automatic |
| Medium | A stray half CSS rule silently dropped the `.chips` rule (area chips had no spacing) | Removed |
| Medium | KaTeX loaded from a CDN with no integrity check | SRI hashes added |
| Medium | A damaged browser copy could be overwritten | It's kept under `kepler:v1:corrupt`, with a notice and a download |
| Medium | A full browser stopped the offline copy silently | A notice appears |
| Medium | Connecting a browser that had its own board could replace GitHub's board without asking | It now asks which board to keep and keeps the other |
| Medium | A PDF's tab lost its file after 2 minutes, so Download and Print failed | Memory is freed when the tab closes instead |
| Medium | Task titles were cut at 140 characters without warning | The limit is now 300, and the fields stop at 300 |
| Medium | Notebook pages over 500 were dropped on load | The cap is now 3000 |
| High (1 Dec) | Typing `/` in a note or card ("and/or", "12/1") jumped to the To-do add bar, so you left what you were writing and it closed | `/` only jumps when nothing is being edited, and only on To-do and the week view |
| Medium (1 Dec) | Selecting text in a window and letting go of the mouse outside it closed the window and lost what you typed | Clicking the dimmed background never closes a window or the project window; use ×, Cancel or Esc |
| Medium (3 Dec) | Reminders on To-do repeated the tasks listed right below them (5 of 6 cards on the real board) | Due-soon tasks and deadlines aren't reminders any more; they're in Today and This week |
| Medium (3 Dec) | "Behind" showed on projects only days into their window with nothing overdue, and "quiet" on projects months away | Behind = a dated task is overdue; quiet only while something is due within 3 weeks |
| Medium (3 Dec) | On phones the N and G badges covered the Launchpad tab | Badges moved to the first row; the tabs have their own row |
| Low (3 Dec) | The drift reminder's **Log …** button did nothing on To-do (it focused the hidden log bar) | It opens the project at Activity |
| Low (3 Dec) | A quick task planned for a later day showed "carried over" on that day (counted from when it was typed) | Counted from the day it was planned for |
| Low (3 Dec) | Reading cards could pass 20 when an old research project was folded in, and the add box vanished without a word | The fold respects the limit; the limit is explained where the add box was |
| Low (3 Dec) | The To-do count showed three times (tab badge, Today heading, browser title) | Only the Today heading keeps it |
| Low (30 Nov) | A file path in `data.json` containing `..` would have been followed by GitHub API calls | Paths with `.` or `..` steps are dropped on load (`thRepoPath()`) |
| Low (30 Nov) | Opening a CSV or other text file left a blank tab and downloaded it | Text files open as plain text |
| Low | Dragging steps inside a task did nothing | It now saves the new order |
| Low | Sim pages were never freed from memory | Freed when their tab closes |
| Low | Dead code and a duplicate function | Removed |
| Performance | Scroll repainting, double serialization on each change, a full serialization on each notebook redraw, and a storage write on each redraw | See section 7 |

**Added after the check** (28 Nov 2026), each with its own browser tests (79 checks, all passing), the robustness tests and the smoke test re-run:

| Feature | Where in the code |
|---|---|
| The opportunity watcher's route into Polaris (9 Dec): the scheduled watcher writes to a spreadsheet shared view-only by link, and the data repo's daily Action brings its new and changed calendar entries into `data.json` and its finds into `mail/found.json` | No app code. Data repo: `mail/watcher_import.py`, the first step of `.github/workflows/notices.yml`, `mail/watcher-imported.json` |
| High priority on calendar entries (8 Dec, the owner's request): a **High priority** box in an entry's window; a small star-gold ★ by its name; first on its day, in Coming up and in To-do's line | `pri` in `normalize()` (opps) and in `oppAll()` (its sort), `oppPriFirst()`, `oppStar()`, `oppNext()`, `oppLineSync()`, `oppHeadHTML()`, `oppRow()`, `oppEdit()` (`#op-pri`), `--gold`, `.opp-star`; tests: `priority_star()` in `polaris-feature-test.py` |
| Hard days (8 Dec, later, from the hard-day simulation): Today starts with today's final deadlines and the first task, then **The rest of today**; no Today or This week count and no Weekly review word on hard days; **Start fresh** in the Sort window moves the waited quick tasks to Later in one tap (with Later almost full, it moves what fits and says how many stay) | `hard`, `one`, `oneHTML` in `renderTodo()`, `ui.todayAll`, `td-rest` (and **Show all** in `td-place`), `.td-rest`; `freshStart()`, `data-swall` in `openSortWaited()`, `.sw-fresh`; the `hard_days` test in `polaris-feature-test.py` |
| Fixes from the 1,000-person simulation (8 Dec, later): a damaged, missing or out-of-date browser copy can no longer be sent over the GitHub board (it took the board back or emptied it); no cap on notes or Important lines; search reads every word in any order, comments, reading cards and Important lines; a pasted link without a DOI keeps its link, the same paper isn't added twice, and **Find by title** fills a card after you confirm; numeric dates after a cue word or with a year, no weekday after "the" or for SAT in capitals; .bib and Copy as LaTeX write symbols as LaTeX; text both devices changed is merged line by line; AoE as a time zone; dismissing a sync notice frees its kept copy | `syncSave()` (`localFull`), `forgetSync()` and `loadLocal()`, the guard at the top of `ghReconcile()`, the order in its same-board branch; the page and mark loops in `normThesis()`; `thHit()`, `thHay()`, `thCardHay()`, `thWords()`, `thFold()`, `thAll()`, the Reading cards and Important groups in `renderThList()`, `th-card-go`; `thPaperDup()`, `thRefByTitle()`, `ui.thRefPick`, `th-ref-use`, `th-ref-no`, the `th-card-add` and `th-ref-look` submits, `.th-topic-t` wraps; `WHEN_MD` and the numeric and weekday branches in `parseWhen()`; `TEX_SYM`, `texSym()` in `thBib()` and `texInline()`; `merge3(…, key)`, `mergeLines()`, `mergeBlocks()`; `zoneName()`, `ensureTzList()`, `whenRead()`; `notice-x`; five new tests in `polaris-sync-test.py`, the `library` test in `polaris-feature-test.py` |
| A note titled Habits gets a pin under Important (8 Dec, the owner's request) | `thHabitsPage()`, `HABIT_ICO`, `renderThList()` (the pin, and the note left out of its section list unless you search) |
| Star Chart theme, replacing Mission Blue: jjok-indigo night, hanji text, celadon for done, the ember core in every Polaris star, the 1395 chart's rings around the logo, 북극성 under the name, new icons (8 Dec) | the `:root` tokens and their notes (`--ember` is new); every hard-coded blue-grey in the CSS moved to the new family; `.logo-btn::before` (the rings), `.ember`, `.title-ko`; `<circle class="ember">` in `#btn-focus`, `NORTH_ICO`, `.calm-star` and `.intro-star`; the theme colour in the `<head>` and the manifest; the favicon; the three icon PNGs |
| Read counts on reading cards: `read/total` on each group header (green when all are read) and on the Reading cards pin (8 Dec, the owner's choice) | `thGroupHTML()` (the `L.archive` branch now shows the count, `.th-sec-c.is-all`; `.th-grp-ok` removed), `thToolCount()` |
| The intro flipped: the North Star line on top, large, word by word, the quote small under it; a nebula, a shooting star and two satellites in its sky (7 Dec, last) | `introOpen()`, `.intro-sb`, `.intro-ns .w`, `.intro-fig`, `.intro.has-ns`; `skyFx()`, `skyNebula()`, `skyMovers()`, `sky.fx`, `SKY_NEB_M`, `skyStart(cv, fx)`, the frame limit in `skyFrame()` |
| The intro every 4 hours, about 15 s on screen, and a tap on the name Polaris plays it again (7 Dec) | `INTRO_H`, `introSlot()` and `introQuote()` by 4-hour block; the timer in `introOpen()`; `#btn-intro` and `.title-btn` |
| The intro, twice a day; N's quotes trimmed to 100 with one-name credits (6 Dec) | `introMaybe()`, `introOpen()`, `introClose()`, `introQuote()`, `INTRO_KEY`, `.intro*` styles; `sky.cv` and `skyStart(cv)`; the `1` flag in `CALM_Q` |
| Audit fixes (6 Dec): each tab keeps its own sync record; a read that began before a save landed is dropped; uncapped lists (reading cards) no longer cut at 300; `dayOrder` kept by `normalize()`; the project kind shows again (a second `areaOf()` had replaced it); one delete for a project, with its notes' files; rate limits retry by themselves; Python sims sealed in a sandboxed frame and plots checked; read-only mode, viewer leftovers, the sample board, the hidden sync button and unused values removed. New: comments on notes, Ctrl+Shift+N / Ctrl+Shift+C, Esc leaves N from anywhere, drag between Today and Later | `syncMem` in `syncRec()`/`syncSave()`; `pushSeq` in `ghPush()`/`ghPull()`; `L.cap` in `normThesis()`; `dayOrder` in `normalize()`; `tabOf()`; `deleteNow()` from the Edit window and the Library; `e.retry` in `ghError()`/`ghFail()`; `pyFrame()`, `pyPost()` and the `message` listener, the figure filter in `thRunMsg()`; `thCmtsHTML()`, `thCmtCard()`, `thCmtPlace()`, `thCmtActivate()`, `thCmtFromSel()`, `thCmtSet()`, `thCmtAct()`, `thCmtSubmit()`, `comment` in `TH_PENS`, `thPaint()` and `thPageKey()`, `.th-cmt*` styles; the global keydown in `mount()`; `dragZones()`/`dragOver()` in the drag code; `polaris-sync-test.py`, `polaris-feature-test.py` |
| Weekly repeat for quick tasks ("every fri"); the Weekly review word stays every day until done, and the review is shorter; the reading-card add box on top; taller phone tap areas (5 Dec, from the lazy-user simulation) | `rep` in `parseWhen()`, `normalize()` and quick tasks; `DAY_NAMES`, `repOk()`, `repNext()`, `quickDone()`, `skip` in `waitAct()`/`openSortWaited()`, `#qt-rep`; `rvB.hidden` in `renderTodo()`, `fin` and `.rv-fold` in `openReview()`; `addBox`/`L.archive` in `thToolHTML()`, `.th-add.is-top`; the phone block after `.gnc` |
| G·N·C lights up as one when synced; Research header tidied on phones (4 Dec, last) | `ghSub()` toggles `is-on` on `#sync-badges`; `.gnc.is-on` styles and a solid `.gnc` background; `th-plan-sn` and `.th-plan.is-bare` in `renderThHead()`; the phone rules next to `.rs-today` (equal stage dots, stage line, Left off on two lines, 18 px title, taller notebook buttons) |
| Note and Later as one quiet line of two links, one panel open at a time (4 Dec, later) | `.tdx` / `.tdx-b` in the To-do shell (`#nbar-h`, `#lbar-h`), `.nbar:not(.is-open)` hidden; `fnoteOpen()` and `laterOpen()` fold each other; the first line / top item is the links' `title` in `fnoteSync()` and `laterSync()`; the old `.nbar-h`, `.nbar-k`, `.nbar-p`, `.nbar-c` styles removed |
| Overdue in amber instead of red; North Star line on Compass; Later in the weekly review (4 Dec, later) | `.task.is-late .task-meta` uses `--warn` and the `:root` colour notes; `northStar()`, `openNorthStar()`, `NORTH_ICO`, `.cp-north*`, `cp-north` in `initCompass()` (stored in `mission.goals[0]`); `later`, `lpicks`, `rv-later` and the **Not now** button in `openReview()` |
| Later: a parking lot for to-dos that can wait, under the Note (4 Dec) | `later[]` in `normalize()` (`LATER_MAX`), `laterSync()` (called from `render()`), `laterOpen()`, `laterAdd()`, `laterToToday()`, `taskToLater()`, `openLaterItem()`, `initLater()` (from `mount()`); `later` in `applySort()`; `pd-later` in `openPickDay()`; `qt-later` in `openQuickTask()`; `#lbar` in the shell and the `.lbar*` styles; `polaris:later-open`; `hasContent()` counts Later items; the smoke test parks an item and brings it to today |
| Next time line (removed 1 Dec at the owner's request; `thesis.next` is still kept in the data) | none |
| Look back | `lbToday()`, `lbHTML()`, `polaris:lookback` |
| Reading-card takeaway | `L.take` on `lit.papers`, `it.take`, `data-tk` input handler |
| Reading-card focus line (8 Dec) | `L.focus` on `lit.papers`, `it.focus`, `data-fc` input handler, `.th-focus` in `thCardHTML()`, `.th-nowread-b` / `.th-nowread-f` in `thReadLine()` |
| Paste a list | `pastedLines()`, `listLines()`, paste listeners on `#td-text`, `#ta-title`, a task card's step box, `#th-r-new` and card bars |
| Token warning | `exp` in `kepler:github`, `ghSeenExp()`, the reminder keyed `token` plus the date, `openSync(problem, renew)` |
| N as deep space: a slowly drifting starfield, and it arrives from black (6 Dec) | `#calm-sky`, `.calm-sky`, `SKY_V`, `SKY_DIR`, `skyBuild()`, `skyGlow()`, `skyDraw()`, `skyFrame()`, `skyStart()`, `skyStop()`, `calmStill()`; `.calm.is-lit` and its staged transitions; the `.calm` background is now black and its fade 0.35 s |
| Bumblebee line | `BEE_HTML`, `hardDay()`, `#bee` |
| The name Polaris is plain text (4 Dec, last) | `#board-title` is an `h1` instead of an input; its listeners and the `renderHeader()` lines that filled it are gone; `state.title` stays in the data, unused |
| Backup window and Google Calendar removed (4 Dec, last) | removed `openBackup()`, `keptList()`, `#btn-backup`, `#mm-backup`, the whole `= Google Calendar` block (`gcal*`, `gis()`, `loadTok()`, `openGcal()`), `calBadgeVis()`, `#mm-gcal`, the calendar sign-in reminder, `gcalKick()` in `commit()`, `gcal` in `normalize()` and the unused `dueItems()`; kept `keepCopy()`, `keptBtn()` and `downloadKept()` for the sync notices |
| The star is the focus switch; G·N·C; Compass off the tab row; Journal removed (4 Dec, last) | `#btn-focus` wraps the logo; `state.focus` is now a tab (`todo`/`thesis`/`apply`); `focusTarget()`, `areaOf()`, `workItem()`, `#focus-dl`; place focus and `#focus-line` removed; `#sync-badges.gnc` with `#sb-g`, `#sb-n`, `#sb-cp` (a link to `#compass`); `#sb-c` removed and the calendar status put on `#mm-gcal`; Journal removed: `#btn-journal`, `cpJournalHTML()`, `renderCpJournal()`, `cpJDraft()`, `CP_J_SHOW`, `thJSplit()`, `thHHMM()`, `BOOK_ICO`, the `cp-j-*` actions and `.th-j*`/`.cp-j*` styles; `normThesis()` drops `journal` |
| Updates show on the next open (4 Dec) | `sw.js`: the page is fetched with `cache: 'no-cache'` instead of navigation preload (which read GitHub Pages' 10-minute browser cache); `CACHE` bumped to `polaris-v3` |
| Focus on a place (4 Dec, later; replaced the same day by the star, which focuses whole tabs): one tap on the open place hid every other place, tab and side list until End; synced; no time limit; another place's final deadline today breaks through; the place header shows even when today has one place | `state.focus` in `normalize()`, `focusId()`, `focusViewOk()`, `focusSync()` (called first in `render()`), `focusStart()`, `focusEnd()`, `#focus-line` in the tab row, the focus filter at the top of `renderTodo()`, `waitedItems()` filtered too |
| Calm pass (4 Dec): places on Today with a Left off line; Research as a task place; Move to a project; tasks that waited sorted in one window (no Pick a day per row); reminder cards moved to the weekly review; reading cards without a limit or counts; no status pills; suns, Journal and Library actions on hover; empty This week hidden | `placeOf()`, `placeGet()`/`placeSet()` (`polaris:place`), `todayPlacesHTML()`, `resumeHTML()`, `initResume()`, `p.resume`, `thesis.resume`, `t.place`; `thMoveToProject()`, `th-to-proj`, `th-here`; `waitedItems()`, `openSortWaited()`, `waitAct()`; `renderReminders()` trimmed and `openReview()` extended; `archive: true` on `lit.papers` (replaces `cap`, `capMsg`, `showCap`), `thNextRead()`; `stSelect()` removed; the 4 Dec CSS block at the end of the first `<style>`; `thQuiet()` redraws the notebook list only when it's on the page |
| Journal moved to Compass, all note groups folded (1 Dec) | `cpJournalHTML()`, `renderCpJournal()` (skips redraws while you're in a Journal box), `cpJDraft()`, `CP_J_SHOW`, `ui.cpJOpen`, `#cp-bar` (← Compass), the handlers in `initCompass()`; `ui.thSecs` and `ui.apSecs` (in memory, so every visit starts folded) |
| N: settle in before work (2 Dec) | `#sb-n`; `CALM_Q` (100 quotes since 6 Dec), `calmQuote()`, the `calm*` functions and `.calm*` styles; `polaris:calm-min` |
| Projects as pages, laid out like Research: tasks as cards with steps and their own notes, notes open big, old project notes moved out of Activity (3 Dec, last) | see **Project page** in section 5; the old pop-up (`#hub`, `hubHTML`, `renderHub`, `saveHubNotes`, the `.hub`/`.hub-panel` styles) and the task window's step list were removed |
| Paper library (DOI/arXiv lookup, Cite, BibTeX, Export .bib), Reading status and the one-paper line, takeaway prompt, citations in notes with Mentioned in, Copy as Markdown/LaTeX, Download .md, Outline, your constellation; old Claude-viewer code removed (3 Dec, last) | `thRefParse()`, `thRefLookup()`, `thFromCrossref()`, `thFromDataCite()`, `thRefFetch()`, `thRefKey()`, `thRefNorm()` (in `normThesis()`), `thBib()`, `openCite()`, `openRefEdit()`, `thRefHTML()`, `thRefRename()`; `reading` in `TH_TOOLS`, `thReadOrder()`, `thReadLine()`, `ui.thTakeAsk`; `CITE_MD`, `CITE_TEX`, `citeChip()`, `thCiteIndex()`, `citeSig()` (in `thPageKey()`), `thMentions()`, `thGoCard()`; `thPageMd()`, `mdToTex()`, `texInline()`, `texList()`, `MD_SEP`/`mdCells()` (shared with `mdToHtml()`); `thSkyHTML()`, `thHash()`, `ui.thSkyNew`; `copyText()`, `saveFile()`; removed `HEAD`, `buildDocument()`, `isBusy()` and the artifact branches of `trySave()`/`initStorage()` |
| Arranging the research notebook by dragging, and `Group: name` notes gathered under their group (3 Dec, later) | `thInSec()`, `NB_GROUP`, `thNbKey()`, `thNbOrder()`, `thNbFlat()`, `thNbSort()`; `ord` kept on notebook pages in `normThesis()`; `.th-item` allowed by `NO_GRAB`; `renderThList()` waits while a note is being dragged |
| Pick a day; N's first step and gradual exit; Look back asks first (3 Dec) | `openPickDay()`, `pickBtn()`, `td-pick`; `#calm-step-f`, `calmBegin()`, `calmClose()` with `CALM_FADE` / `CALM_LIFT`; `c:` refs in `lbToday()` / `lbItem()`, `ui.lbShow`, `th-lb-show` in `lbHTML()` |
| Launchpad to-do (three open, strictly), star-gold bee, bold credit (1 Dec, last) | `apply.todo` in `normApply()`, `AP_TODO_MAX`, `apTodoHTML()`, `apTodoOpen()`, `apTodoEdit()`, the `ap-todo-*` actions in `apAct()` and the `ap-todo-add` submit; `.bee-ico` stroke and `.bee-by` weight; the quiet opacity moved from `.bee` to its words |
| Mission Blue colours, separate orbit limits, Done fold (1 Dec) | the `:root` tokens and their reasons; the Note bar on the panel colour; `FOCUS_MAX`, `ORBIT_GROUPS`, `orbitGroup()`, `inOrbitOf()` in the reminders, the Parking lot and the week view; parked applications last and dimmed in `apHomeHTML()`; `.td-done` with `todoShowDone` in `renderTodo()`; the library tiles' backgrounds (were malformed) |
| White star, header order, no drawing on Launchpad (1 Dec) | the white `.logo` and white-star icons; `#btn-new-project` and `#btn-journal` moved before `#sync-badges`; `body[data-view="apply"] #btn-new-project` hidden; the Launchpad rocket removed |
| One colour theme, no + New project on Research (1 Dec) | the tabs are all alike (`is-hot` is gone) and the current one is the accent; `body[data-view="thesis"] #btn-new-project` hidden |
| Research without a project layer; Journal in Compass's header (1 Dec) | `thFoldResearch()` in `normalize()`; removed `thProjBlock()`, `thPieceRow()`, `thPastRow()`, `thLinkChip()`, `thLinkKey()`, `thAutoLink()`, `openResearchProject()`, the `th-r-*` and `th-plink-*` actions and their styles; research pace left `hardDay()`; `#btn-journal` with the `body.cp-j-open` class |
| Short, quiet starting texts; Apply renamed Launchpad; references folded (1 Dec) | placeholders in the markup, shorter `TH_CANVAS` hints and card field hints, `input::placeholder` colour `#4c546b`; the tab label and `apHeadHTML()`; `ui.apRefs` and `ap-refs` in `apAct()`, also in `thPageKey()` |
| Note bar, 3-hour fade (1 Dec, later) | the `#nbar` bar with `fnoteOpen()`, `fnoteSync()`, `nbarGrow()`; `STAR_HOURS = 3` and `fadeNote()` |
| Projects at a glance, To-do note, Launchpad references (1 Dec) | `trackHTML()`, `initFnote()`, `fnoteSync()`, `fnoteFlush()`, `thMoveToNote()`, `apRefsHTML()`, `apRefNew()`, `apRefUpload()`; also `thQuietFlush()` so typing in progress is saved when the page closes |
| Launchpad tab, first called Apply (1 Dec) | `thSpace()`, `isApPage()`, `normApply()`, `apHomeHTML()`, `apHeadHTML()`, `renderApList()`, `apAct()`, `apDocEdit()`, `apRecEdit()`, `apMark()` for new pages, `opts.area` and `opts.starter` in `openProject()` |
| Follow-ups and kept blank lines (30 Nov) | `block.at`, the `is-add` section in `thChatHTML()`, `thSplitFollowUps()` with `thSerialize()`, `mdToHtml(text, gaps)` and the `md-gap` lines, the empty-line rule in `htmlToMd()` |
| Done mark in notes (30 Nov) | `done` in `TH_PENS` and `penLayer()`, `DONE_TICK`, the `is-first` check added in `thPaint()`, `mark.th-a-done` CSS |
| Files on notes and chats (30 Nov) | `page.files`, `thPageFilesHTML()`, `thUploadPageFiles()`, `thOpenRepoFile()` (shared with cards), `#th-page[data-pg]` for drops, the paste listener in `initThesis()` |

**Known limits** (not bugs, or not worth fixing)

- If a merge happens while a dialog is open, saving that dialog may change an outdated copy of the item. This is rare; close and reopen the dialog.
- Only one copy is kept in `polaris:backup`, offered as **Download it** in the sync notice. The next merge or replacement overwrites it. GitHub's history keeps every saved version anyway.
- Without GitHub, the board lives in one browser only. Clearing that browser's data deletes it, so connect GitHub.
- KaTeX and Pyodide need internet the first time they're used.
- Finished quick tasks are deleted after 30 days. Ended projects leave the board after 7 days but stay in the Library under Show archived. The project window doesn't offer Research as a kind (an old research project keeps it).
- Ticking the same weekly task on two devices before they sync makes two next ones (each device makes its own). Delete one.
- Built-in caps, by design: 12 links or files per card, 12 groups, 4 umbrellas and 300 items in a list that has a cap (reading cards, sims, runs, feedback and defense questions have none). Notes and Important lines have no cap since 8 Dec.
- Dates: "at 3" isn't read (no am or pm), nor a date in the middle of a sentence ("send it by fri to the team"); a weekday after a noun ("health mon") is still read as a day. The chip shows what was read, and × keeps the text.
- **Find by title** asks Crossref only, so a preprint that exists only on arXiv isn't found by title; paste its arXiv link instead.
- When storage is full, this browser's offline copy stays at the last board that fit: open Polaris online to see the newest, and edits made offline are kept only until the page closes.
- Looking up a paper needs internet and the public Crossref or DataCite service; everything else on the card works without them.

---

## 9. Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| **Not synced · Fix** (red) | GitHub refused the token, which may be expired, mistyped or missing a permission, or the repo was renamed | Tap **Fix** and paste a new token (steps below). Your changes are safe in this browser and are sent as soon as it works. |
| **Offline · saved on this device** | No internet, or GitHub is down | Nothing to do: it sends when the connection is back. Don't clear this browser's data until it has synced. |
| "Changes from another device were merged…" | Two devices changed the board before syncing | Look over the board. If something is missing, **Download it** from the notice, or open an earlier `data.json` in the data repo's history (steps below). |
| "GitHub had a newer board, so Polaris loaded it…" | The first sync in this browser found a newer board | Same as above. The old copy is kept. |
| "Polaris couldn't read the copy saved in this browser…" | Browser storage was damaged | If GitHub is connected, nothing is lost. Download the damaged copy if you want to keep it. |
| "This browser is out of room…" | The board is larger than browser storage (about 5 MB) | Delete pasted chats you no longer need (files aren't stored in the browser). GitHub sync still works. |
| An old version is still showing after an update | The offline helper served its saved copy because the network failed or was slow | Reload once more. If it's stuck: DevTools → Application → Service workers → Unregister, then reload. |
| Blank page after an update | A JavaScript error in the new version | Revert the commit in the public repo, then reload. Check the console for the error. |
| The star is gold and only one tab is left | Focus is on, maybe started on another device | Tap the star to end it. |
| Where did the Compass tab go? | It's **C** in the G·N·C control (top right): Compass is a guide, not a work area | Tap **C**. |
| A sim or file won't open | Pop-ups are blocked, GitHub isn't connected, or the file is missing | Allow pop-ups for the site, check the G badge, then re-add the file. |
| No paperclip on a note | GitHub isn't connected in this browser (files live in the data repo) | Connect GitHub with the **G** badge. |
| Math shows as `$…$` | KaTeX couldn't load (offline the first time, or the CDN is blocked) | Reload when you're online. |
| "Python couldn't start here" | Pyodide needs internet the first time | Try again when online. |
| A reminder is gone | It was dismissed for today, or it's one that now lives in the weekly review | It comes back tomorrow if it still applies. |
| "Your GitHub token expires in N days" | The end date entered in the GitHub window is within a week | Tap **Renew** and follow the steps below. Dismiss hides it until tomorrow. |
| The bumblebee line sits at the top of To-do | Something is overdue, or a final deadline is within 3 days | Nothing to fix. It goes back to the end of the page once the day eases. |
| Today shows one task and **The rest of today** | It's a hard day (the same days the bee line moves up), so Today starts with one thing | Tap **The rest of today**, or a place's name, to see everything. |
| Look back shows something you don't need | It picks from your older notes, Important lines and card takeaways | **Dismiss**: it won't bring that one back for 30 days. |
| A note doesn't join its group | The group needs a space after the colon (`Thesis: intro`), the same name, and the same section (stage or Parking lot) | Rename it so the part before the colon matches, or move it to the group's stage. |
| A project's notes show up in Research's notebook, or a project still opens as a pop-up | That device runs an older Polaris, which doesn't know project notes (it files them as research notes when it saves) | Reload Polaris on every device after an update. If any notes landed in Research, ask to have them moved back (each needs `space: 'proj'` and its `pj` again). |
| The notebook order jumped back on one device | That device still runs an older Polaris, which doesn't keep the order | Reload Polaris on it once, then drag again. |
| The Later list emptied on one device | A device still on an older Polaris saved the board (it doesn't know `later`, so it drops it) | Reload Polaris on every device after an update. The items are in GitHub's history: open `data.json` from the commit before, copy its `later` part, or restore that version with Backup. |
| A card's reference or its Reading status vanished | A device still on an older Polaris saved the board (it doesn't know `ref` or `reading`, so it drops them) | Reload Polaris on every device after an update, then look the paper up again. |
| **Look up** says it couldn't reach the citation service | You're offline, or Crossref/DataCite is down or blocked on this network | Try again later, or **or fill it in yourself**. Nothing else in Polaris depends on these services. |
| **Look up** says no record was found | The DOI is mistyped, or it's registered somewhere other than Crossref and DataCite (rare) | Check it on doi.org, or fill the details in yourself. |
| A citation shows as a dashed key | No reading card has that cite key | Check the spelling, or add the card and give it that key in **Edit**. |
| "Already in your list" when adding a paper | That DOI, arXiv ID or link is on a card already | Nothing to do: that card opens. |
| **Find by title** shows the wrong paper | Crossref's closest match by title isn't always the one | **Not it**, then paste its DOI, or fill it in yourself. |
| A date like `12/15` wasn't read | Bare numbers are often not dates (gains, fractions), so they need a cue | Write **due 12/15** or **by 12/15**, or add the year. |
| "Two tasks waited a while · Sort them" at the top of Today | They've waited in Today for 2 days or more | Tap it and give each a day, Later, or let it go. The line goes away once none is left. |
| Today shows one place open and the rest folded | You tapped a place to work there | Tap another place, or **Show all**. Tomorrow starts with every place open anyway. |
| A Left off line or a Research task vanished on one device | A device still on an older Polaris saved the board (it doesn't know `resume` or `place`) | Reload Polaris on every device after an update. |
| The reminder cards (Doing, orbit, waiting) are gone from To-do | They moved to the weekly review on 4 Dec | Open ⋯ → Weekly review, or the **Weekly review** word next to Note (there every day until this week's review is done). |
| A weekly task stopped repeating on one device, or two next ones appeared | A device still on an older Polaris saved the board (it doesn't know `rep`, so it drops it), or two devices ticked it before syncing | Reload Polaris on every device after an update. Turn the repeat back on in the task's window (**Every week**), or delete the extra one. |
| The music stops when N closes instead of fading | Spotify's player can't be faded by a web page | Nothing to fix: it stops at the darkest moment of the fade. |

**Get an old version back**

1. On github.com, open the data repo, then `data.json`, then **History**.
2. Open the commit from before the problem, view the file, choose **Raw**, and save it as a `.json` file.
3. Put it back as `data.json` with git on a fresh clone of the data repo (or ask Claude to), with `rev` set 1 above the current board's, and commit. Don't use GitHub's upload page (rule 6).
4. Polaris merges it on its next sync. Nothing in the history is lost.

**Renew the GitHub token**

1. Go to github.com/settings/personal-access-tokens. Either open the current token and choose **Regenerate token** (it keeps its settings), or make a new fine-grained token:
   - Under Repository access, choose **Only select repositories**, then pick the data repo.
   - Under Permissions → Repository permissions, set **Contents** to **Read and write**.
2. Choose an expiration date and copy the token.
3. In Polaris, tap **Renew** on the reminder, the red **Fix**, or the **G** badge. Paste the token, enter its date under **Token expires**, then **Save and sync**.
4. Do this on each device. The old token stops working once it's regenerated or expires.

**Set up a new device**

1. Open the site and tap **G**. Enter the repo (`<user>/polaris-data`), the branch (`main`), the file (`data.json`) and the token.
2. If the browser already has a board, Polaris asks which one to keep.
3. Install it as an app: in Safari, Share → Add to Home Screen; in Chrome, Install.

---

## 10. Changing Polaris safely

**Workflow**

1. Get `index.html` from the public app repo, plus `sw.js` only if you're changing offline behavior. Never ask for or commit `data.json`. If real data is needed for testing, the owner gives you a copy for local use only.
2. Make the smallest change that does the job. Keep everything in `index.html`, in plain ES5-style JS (`var` and `function`), with no libraries and no build step.
3. Follow the conventions in section 3. In particular, add any new saved field to `normalize()` or `normThesis()` with a default, and keep old data loading. Devices still running the previous version will keep syncing for a while.
4. Check the syntax. Extract the `app-script` block and parse it, with `node -e "new Function(require('fs').readFileSync('app.js','utf8'))"`, or lint it with ESLint (`no-undef`, browser globals).
5. Run `python polaris-smoke-test.py index.html` (it needs Playwright: `pip install playwright`, then `playwright install chromium`). Pass a copy of `data.json` as a second argument to test with real data, locally only. It visits every tab (Launchpad too) at laptop and phone size, adds a task, checks it reaches a fake GitHub, opens and leaves N, parks a task in Later and moves it to today, and fails on any script error.
6. Run `python polaris-sync-test.py index.html` (add a local copy of `data.json` to check the real board too) and `python polaris-feature-test.py index.html`. Both print PASS or the failures.
7. Click through what you changed in a real browser, at 1366 px and 390 px wide, with the console open.
8. **Privacy check**: search the public files for the owner's private words: names of people, research topics and project names. The owner keeps that list. It isn't in this handbook on purpose.
9. If `sw.js` changed, bump `CACHE`.
10. Release (section 2). Open the site and reload once.
11. To undo, revert the commit in the public repo.

**Checklist for a change that touches saved data**

- [ ] The new field is added to `normalize()` or `normThesis()`, with a default for old boards
- [ ] Loading a board twice gives the same result, so `normalize(normalize(x))` equals `normalize(x)`
- [ ] Old boards load without errors
- [ ] The change goes through `commit()`, and the new data appears after a reload
- [ ] With two browser profiles each changing something different, both changes survive (the merge)
- [ ] The privacy check is clean

**Checklist for a change that shows user content**

- [ ] Every user string goes through `esc()`, or through `mdToHtml()` for Markdown
- [ ] Files from the repo that can run code open only through `thOpenSealed()`
- [ ] Nothing new calls `JSON.stringify(state)` in a render path
