# Vision: Universal Video Analyzer and Video Production Studio

This document describes what the two projects are meant to become, the decisions that shape them, and the roadmap. It is the reference for planning; each project's README describes what exists today.

It lives in the **AI Video Studio workspace** (`Video AI Projects/AI Video Studio/`), next to both repositories:

```
AI Video Studio/
├── CLAUDE.md, README.md, docs/      shared workspace repository
├── universal-video-analyzer/        library engine (UVA)
└── video-production-studio/         web UI (Library now, Studio later)
```

## 1. What we are building

One person has a growing library of footage, audio and images on external drives, and produces episodes from it. The system should support three jobs:

1. **Explore the library.** Import folders with any number of subfolders, process the files once, then browse and search them by content (what is said, what is shown, where, when) without starting any production.
2. **Produce an episode.** Discuss a topic with an AI assistant. The assistant knows what is in the library, picks the right clips, and assembles a timeline that opens in DaVinci Resolve. It can take previous episodes into account, or work on an independent episode.
3. **Fill the gaps.** When the assistant needs material that does not exist yet, it says so: footage to find, stock to take, audio or video to record. New material enters the library, gets analyzed like everything else, and becomes available to the episode.

## 2. Decisions

Recorded on 2026-12-13. Revisit them only on purpose.

| # | Decision | Consequence |
|---|---|---|
| D1 | **Free first.** Use free and local tools wherever possible; use a paid AI subscription only for what cannot be done for free. | All analysis (FFmpeg, Whisper.cpp, vision models, embeddings, search) runs locally. |
| D2 | **The AI assistant is an existing subscription, not an API.** It may be Claude Code, Cursor, Antigravity or another agent, and it may change. | No LLM API keys and no embedded chat in the app. The app exposes **tools** (MCP server, plus a CLI with JSON output as a fallback) that any agent can use. |
| D3 | **Spend as few tokens as possible.** | Tools return compact, ranked, paginated results; summaries are precomputed locally; deterministic work is done by code, not by the agent. See section 5. |
| D4 | **DaVinci Resolve, free version first.** | Integration starts with a timeline file that Resolve imports. Live scripting is a later, optional step. |
| D5 | **Local web app on localhost.** | One browser UI; a desktop wrapper can come later if needed. |
| D6 | **Media lives on external HDDs; typically up to about 1,000 source files per episode.** | Sequential, disk-aware processing; fast caches on the internal SSD; the library stays browsable when a drive is unplugged. |
| D7 | **Two repositories, one user interface.** Universal Video Analyzer (UVA) is the library engine; Video Production Studio (VPS) is the production app and hosts the UI. | Library and Studio are two sections of one app; the backends stay separate and talk through a versioned API. |
| D8 | **No people/face recognition for now.** If it is added later, it uses free local models only. | Listed under future ideas. |
| D9 | No symlink following in scans; semantic search comes with visual analysis, not before. | (From iteration 004.) |
| D10 | **One workspace, separate repositories.** `Video AI Projects/AI Video Studio/` holds the shared documents (this vision, the iteration log, shared `CLAUDE.md`) in its own small git repository; each project inside it is an independent git repository with its own history, remote and pull requests. | Recorded 2026-12-15. Open Claude Code and the editor at the workspace root. One iteration log for all repositories (see `docs/iterations/README.md`). |
| D11 | **Timelines are exported as native OTIO with plain file paths.** | Recorded 2026-12-17 after iteration 016. The free DaVinci Resolve 21.2 imported such a file completely: every clip found, correct order and in-points, 29.97 fps, rotated and 120 fps iPhone footage, a vertical clip with a Cyrillic file name, a still and a separate voice-over track. `file://` URLs in OTIO were not found by Resolve. The OTIO adapters for FCPXML and FCP7 XML were rejected: they cannot write 29.97 or 120 fps sources, the FCPXML lacked the `<library>` Resolve requires, and the FCP7 XML audio had no source tracks, so it was silent. |
| D12 | **Shot descriptions come from Qwen2.5-VL 3B** (Q4_K_M with its Q8 projector, about 2.6 GB) **run by llama.cpp's `llama-server`.** | Recorded 2026-12-18 after iteration 021 on the Apple M1 with 8 GB. It gave the most detailed, accurate descriptions and followed the requested format; 13 s per keyframe (median, under heavy swap), about 2.8 GB of memory. SmolVLM2 2.2B was faster (5 s) but thin and ignored the format; Gemma 3 4B was as good but 92 s per keyframe here; Moondream2 does not run in this llama-server. All small models invent text (place names, airlines) when asked for signs, so prompts must not ask for it and descriptions' text is unreliable. |
| D13 | **Quality decides only between alternatives; speech is decided by its content.** | Recorded 2026-12-18 in iteration 024 with the user. Most takes are fine, so the question is which of several takes of the same view to use, not good versus bad. Shots are compared (by the user, and later by the best-take score) only with alternatives: similar views (CLIP), from the same video, filmed within minutes, at the same place (GPS) the same day, or without a location within two hours (iteration 025). Shots with speech are not judged by looks: what is said decides, and looks only break ties between takes of the same words. |
| D14 | **One library, work in projects.** A **project** is one trip or topic (for example a country) or an independent video; it bounds the material an episode works with. A **series** is a show such as the travel blog: shared style and the history of footage used in any of its episodes. | Recorded 2026-12-22 with the user, before phase 8. The library stays one: every file is analyzed once, and the user's ratings stay together. A project's material is defined by folders (new files in them join automatically), single files added by hand, or "footage used in series X" (for an intro of moments from many episodes). A file may belong to several projects. UVA stores the project bounds, because agents search through UVA; search in the UI and through the tools covers the open project by default and the whole library only on purpose, and a file found there can be added to the project. Episodes and collections belong to a project; a project may belong to a series; a project without a series is an independent video. The UI opens in a project (`/p/<project>/…`, so two projects are two tabs). Existing series and standalone episodes migrate to projects. **Refined in iteration 039 with the user: all work happens in a project.** Outside one there are only the projects and their series. A project's folders are its sources: a new folder is scanned, and its Folders page shows each folder's drive and scan. Library, Search, Studio, Taste and Processing work on the project; Library and Search can also look at the footage the project's series used and at the whole library, where a file is added to the project with one click. Travel episodes from different countries are different projects in one series: the series gives the style, the earlier episodes and their footage. A source no project needs is not kept (removal: iteration 040). |
| D15 | **A chat in the app is an optional alternative, through the subscription's own CLI.** | Recorded 2026-12-22 with the user; refines D2's "no embedded chat". A later phase may add a chat panel that runs the agent's non-interactive CLI (`codex exec`, Codex first) with the same MCP tools and the user's subscription, never an API key. Talking to the agent in its own app (Codex, Antigravity, Claude Code) stays fully supported. |
| D16 | **User tags, places and library organization.** | Recorded 2026-12-22 with the user. The user tags files (one or many at once); tags belong to the file, not a project, are filterable and searchable, and the agent sees them. Places come from GPS through offline reverse geocoding (`reverse_geocoder`, GeoNames cities; approved), shown on cards, filterable and visible to the agent; files without GPS may take the place of files filmed nearby in time, marked as approximate. No virtual folders: the project's real subfolders and saved filters organize the library. |
| D17 | ~~**A series may have an opening (title sequence), never required.**~~ **Replaced by D23 in iteration 077.** | Recorded 2026-12-22 with the user. A project has a **kind**: ordinary (a country, a topic, an independent video) or **series opening**; the kind is stored with the project and shown in Projects and Folders, and all special behavior follows from it. The series page creates the opening project ("<series>: opening"); a series has at most one. Everything else works as in any project: its own folders (whole countries or only candidate subfolders, analyzed once and reused by country projects later), the user's "intro" tags, the music as an audio file, and episodes "Opening v1", "v2" that the agent cuts on the music's beats. After rendering in Resolve into a folder of that project, the user picks the rendered file as the series' opening file. Each episode of the series has "With opening", off by default; when on, the export puts the opening file first. Because of its kind, the opening project's episodes do not count as the series' episodes: their footage is not "already used" for the country episodes, and their short beat-cut pacing is not shown as the series' pacing. No project kind "all of the series' material": country projects need not exist before the opening. |
| D18 | **Two levels of analysis; the active project first.** | Recorded 2026-12-22 with the user, for about 20 countries of ~1,000 files each: full analysis takes roughly a minute per file on this machine (descriptions about 11 s per shot), about two weeks for everything. **Quick** analysis (metadata, proxy, poster and filmstrip, shots with picture embeddings) runs for every file that enters the library and is enough to browse and to search by how a shot looks. **Full** analysis (transcription, descriptions, summaries) starts only with the project's "Analyze fully" button (Folders), never just by opening a project; from then on the project is in full mode and files that join it later are analyzed fully too. A series opening project is in full mode from the start (its few chosen files need descriptions for the agent). Full analysis runs with job priority, so the project the user started it for goes first. Folders shows progress (quick done, full n of m); before full analysis the agent can still search by look, and `library_overview` says that speech search is not available yet. Country projects are created early, all in the series, so the material is organized before episodes exist. Library and Search in a project gain the source **"Series material"**: every file of the series' projects, filterable by project; the opening project is filled by choosing from it, not by adding folders. |
| D19 | **The user edits the agent's timeline in the studio.** | Recorded 2026-12-23 with the user, before the series opening (which becomes phase 11, since it needs the same tools). The episode page plays the plan in the browser from the proxies (no rendering; Resolve still renders, D4). The user deletes, reorders, trims (handles, frame steps and the audio waveform to cut at pauses) and inserts clips, and replaces a clip with similar ones: other takes of the same occasion first, then similar shots in the **project by default**, and the series or the whole library on request; for speech, other takes of the same words or similar meaning. Every user edit is saved as a new plan version marked as the user's, through the same checks as the agent's plans, so versions are the undo and the agent sees what the user changed. Voice-over stays at its timeline time; edits that move the clips under it warn and offer to shift it. |
| D20 | **Several tracks; V1 stays magnetic.** | Recorded 2026-12-24 with the user, after the timeline editor (054–055). V1 stays a gapless sequence of clips with their own sound on A1, as plans have always been, so the agent keeps working in order of clips. Tracks above and below are free: a clip there sits at its own timeline time, with gaps allowed. **Audio tracks A2, A3…** (iteration 056) hold voice-over, music and sound extracted from a clip ("Extract audio" detaches a clip's sound to a track, so it can be moved and trimmed apart from the picture, for J and L cuts; the clip is then muted); clips may not overlap within one track; each track (A1 too) can be muted and given a volume. **Video tracks V2+** (iteration 057) hold overlays above V1; the top one shows. The plan's `voiceover` becomes `audio` with a track number; older plans load with their voice-over on A2. The OTIO export writes one track per plan track (D11). **Refined in iteration 073 with the user (CapCut-like):** a video clip and its own sound are one block on every video track; V1's sound stays in the A1 lane linked to the clips, V2+ show their sound inside the overlay block. A V1 clip dragged up becomes an overlay with its sound (V1 closes up); an overlay dragged onto V1 goes in at the nearest cut. A tracks hold only sound that stands alone (music, voice-over, extracted sound); Extract audio uses the lowest free A track or a new one. Its presentation is refined by D24 (default tracks, V1 sound inside its clips). |
| D21 | **Titles are Remotion templates; the studio renders them and places them on V2 at export.** | Recorded 2026-12-24 with the user, after phase 12; Remotion chosen by the user the same day (free for individuals and companies of up to three people; a company licence otherwise). The series opening (D17) stays one rendered file without changing text (music, cuts, the series' name or logo) and leaves a moment for the episode's title. Text that differs per episode is a title: a **template** is a React component in the VPS repository (episode title, place, caption) with parameters (text, colours, timing); the series chooses the templates and sets their style once; the episode has "Title in the opening" (its title by default, the agent may propose one, the user edits it). The editor previews titles with `@remotion/player` from the same components, so what the user sees is what is rendered. At export the studio runs Remotion locally (Node, headless Chrome and FFmpeg) to render the title as video with alpha (ProRes 4444), or a still PNG for a static title, cached by template, text and style, and puts it on V2 over the opening at its time (OTIO, D11). The agent sends only template, text and time (D3). OTIO text generators are not used: Resolve is not expected to turn them into editable Text+. Rejected: one opening rendered per episode (every change means rendering them all again); FFmpeg drawtext or Pillow (simple effects only); Revideo and Motion Canvas (another stack, smaller community); Blender (too heavy for 8 GB). The same templates later serve places and captions inside an episode (the agent knows places from GPS). **Changed by D23 (iteration 077):** there is no opening file; a title is a clip on V2 like any overlay (rendered at export where it sits), and the series ident is a title plus a sting added by one command. |
| D22 | **The user can make an episode alone, from scratch.** | Recorded 2026-12-24 with the user; extends D19. The agent is optional: the user creates an episode in a project (title, brief, series from the project) in the UI, opens an empty timeline and builds it with the same editor (media panel, insert, overwrite, tracks, trims, undo). A plan may be empty while it is being built: an empty or partial plan is saved as the user's version with the usual checks as warnings, and only export requires clips. The agent can take over or continue at any moment, since it reads the same plan and the user's changes (`get_episode`), and the user can continue after the agent. |
| D23 | **No series opening; a series ident made of a title and a sting.** | Recorded 2026-12-25 with the user (iteration 072, done in 077); replaces D17. One opening for every episode no longer fits: it is 2–4 s, optional, and its text always differs; only the music and the style stay. So the series has no opening project, opening file or "With opening". It has a **title template** in its style (font, colours, animation, D21) and a **sting**, an audio file with the series' music accent. In the editor, **"Add series ident"** puts both at the playhead as ordinary clips: the title on V2 over the episode's own footage (different in every episode), with the episode's title as its text by default, and the sting on a free A track. They can be moved, trimmed or left out; a cold open is simply the clips before them, never marked. The agent can add the ident the same way. Old data opens without the opening: a project saved as a series opening becomes an independent project with its files and episodes, and the old episode and series fields are ignored. Built in phase 15. |
| D24 | **Editor defaults instead of choices: default tracks, V1 sound inside its clips, one rule for a new clip's length.** | Recorded 2026-12-25 with the user, from the editor feedback after phase 15; refines D20's presentation and replaces the track targeting of 058 and the length switch of 072. **Tracks:** clicking a track name no longer chooses a target. Insert and overwrite go to V1; an overlay goes to the first free video track above V1 at the playhead; audio goes to the first free audio track (A2+). Dropping on a lane still puts the item on that lane. **Sound:** V1 clips show their own sound inside the clip block, as overlays already do (073); A1's mute and level move to the V1 track head. The plan and the OTIO export are unchanged: camera sound stays on A1 (D20). **Length:** the Length / Shot / Whole file switch is removed. In and out marks win; without marks a new clip takes the shot at the monitor's playhead (a photo or a short file whole); "Add whole file" is a separate command; Replace keeps the clip's length. Built in phase 16 (087–088). |
| D25 | **Titles are styled by the series, per template, and can be overridden per title; a title has a design, not just colours.** | Recorded 2026-12-25 with the user (item 10 of the editor feedback); extends D21 and D23. The series sets a style for each template (ident, place, caption): font from a local file, size, colours, position, animation and **design**, the way the accent is drawn. Designs are a short list of Remotion presets shared by the preview and the renderer, chosen with the user in 089: a line above (today's only one), an underline, a side bar, a box behind the text, a badge (a filled label), or no accent. Animations, also chosen in 089: fade, none, slide up, scale, typewriter. A title on the timeline uses its series style and may override any of it in the editor's title panel, with "Reset to series style"; it is placed by dragging it in the picture, as overlays are (075). Animations grow the same way (for example slide up, scale, typewriter). The agent still sends only template, text and time (tool definitions stay small); style and design are the user's. Built in phase 16 (089). |
| D26 | **The frame size belongs to the episode.** | Recorded 2026-12-27 with the user for phase 18. An episode has `width` and `height` (default 1920×1080), chosen on its page from presets: 16:9 1920×1080, 9:16 1080×1920, 1:1 1080×1080, 4:5 1080×1350, and 4K 16:9 3840×2160 and 9:16 2160×3840. There is no format on the series or the project: each episode sets its own. The frame rate stays 30 fps. The player, title previews and renders, PiP Inspector values and the OTIO export follow the episode's frame. Resolve's Load OTIO window takes the timeline resolution from the OTIO file by default (Resolve manual); the export must write it the way Resolve reads (checked by hand in 104 and 106). |
| D27 | **UI controls come from shadcn.** | Recorded 2026-12-27 with the user for phase 18. Pages use the shadcn components in `src/components/ui/` (style base-nova, already configured in `components.json`); native `<select>`, checkboxes and hand-made switches are replaced by Select, Checkbox and ToggleGroup (101), and new screens use them. Dialogs, tabs, tooltips, buttons, cards and badges were already shadcn. |

## 3. System overview

```
             ┌──────────────── One UI (localhost web app, VPS repo) ────────────────┐
             │  Library: sources, processing, browse, search, requests               │
             │  Studio:  series, episodes, selected clips, timeline preview, export   │
             └───────────────┬──────────────────────────────────┬────────────────────┘
                             │ HTTP API                         │ HTTP API
                 ┌───────────▼────────────┐        ┌────────────▼─────────────┐
                 │ UVA — library engine   │◄───────┤ VPS — production backend │
                 │ assets, jobs, analysis,│  API   │ episodes, context, edit  │
                 │ search, requests       │        │ plans, timeline export   │
                 └───────────▲────────────┘        └────────────▲─────────────┘
                             │ MCP tools / CLI --json           │ MCP tools / CLI --json
                             └───────────────┬──────────────────┘
                                   ┌─────────┴──────────┐           ┌──────────────────┐
                                   │ AI agent (user's   │           │ DaVinci Resolve  │
                                   │ subscription)      │           │ (free)           │
                                   └────────────────────┘           └────────▲─────────┘
                                                                               │ timeline file
                                                          VPS export ──────────┘ (OTIO / FCPXML)
```

**UVA (this repository)** is headless: background worker, HTTP API, CLI and MCP server. It owns:
- assets and their analysis;
- processing jobs;
- search;
- asset requests.

**VPS (separate repository)** owns:
- series and episodes;
- episode context;
- edit plans and timeline export;
- the web UI, including the Library screens, which call the UVA API.

**The AI agent** runs in the user's own tool. It calls UVA and VPS tools, makes creative decisions, and never needs raw media or the databases.

Rules:
- VPS reads library data only through the UVA API, never through UVA's SQLite file.
- Anything that adds media (imports, stock, recordings, generated audio) goes through UVA, so it is analyzed and searchable like everything else.
- Original media files are never modified (non-destructive processing).

## 4. Workflows

### Explore the library
1. Add a source folder (on an HDD); subfolders are scanned recursively.
2. UVA processes each asset through a pipeline of stages, for example: metadata → proxy and thumbnails → transcription → shots → visual descriptions → embeddings.
3. The **Processing** screen shows the stages with their progress, errors and logs, and has retry, cancel and resume. This replaces today's CLI commands (`retry-failed`, `recover-stale`, …).
4. Browse, filter and search. Results are **clips**: an asset with in/out times. Preview them with the proxy player, transcript and keyframes, even when the source drive is unplugged.

### Produce an episode
1. Open or create a **project** (one trip, topic or independent video, D14) and set its material: its folders, and files added from the series' footage or the whole library. Link it to a series (for example the travel blog) to share its style and history.
2. Create an episode in the project with a short brief.
3. In the agent, work on the episode. The agent reads the episode's **context pack**: brief, style, the project's bounds, summaries of previous episodes, clips already used.
4. The agent searches the project's material through tools (the whole library only on purpose), saves chosen clips to the project's collections, and writes an **edit plan** through a tool that validates it.
5. VPS turns the plan into a timeline file. The user imports it into Resolve and refines the edit there.
6. Clips used in the episode are recorded, so later episodes can avoid or deliberately reuse them.

### Fill the gaps
1. The agent creates an **asset request**: what is needed, its duration and purpose, and the acceptable sources (library, stock, record, generate).
2. The request appears in the UI. It is fulfilled by:
   - a better library search;
   - free stock (with license tracking);
   - recording new material and dropping it into an **inbox** folder;
   - later, locally generated audio (voice-over, music).
3. UVA imports and analyzes the new asset, links it to the request, and the episode can use it.

## 5. Working with a subscription AI agent

### Integration
- **MCP server** for agents that support it. Claude Code and Cursor do; check each new agent.
- **CLI with `--json` output** for any agent that can run commands.
- **Episode workspace folder** with plain-text context files that any agent can read.

### Token economy (D3)
1. **Heavy work is local and free.** Transcription, shot detection, visual descriptions, embeddings and summaries are computed once by local models and stored. The agent never looks at frames or full transcripts unless it asks for a specific range.
2. **Compact results by default.** Search returns about 10 ranked clips with IDs, times and one-line descriptions. Details (transcript range, shot list, full description) are separate calls.
3. **Summaries, not raw data.** Each asset, shot group and episode has a short, locally generated summary. The agent reads summaries first.
4. **Context packs.** One compact document per episode and series replaces re-reading old conversations: brief, decisions, previous episode summaries, used clips.
5. **Code does deterministic work.** The agent sends decisions ("clip A 00:12–00:18, then clip B"); tools validate them, compute timecodes and build the timeline. The agent never writes timeline files by hand.
6. **Stable IDs everywhere,** so the agent can refer to assets and clips without repeating their content.

## 6. Storage and performance (D6)

- **External HDDs** are slow at random access. Process one heavy reader per physical drive at a time, read files sequentially, and do all analysis from a local copy of the audio or proxy where possible.
- **SSD cache** (`UVA_CACHE_DIR`) for proxies, thumbnails, keyframes, filmstrips and extracted audio. The UI plays proxies (H.264), which also solves HEVC `.MOV` files that browsers cannot play. Its size is limited (`UVA_CACHE_MAX_BYTES`, 20 GB): least recently used proxies and extracted audio are evicted (098); previews and keyframes stay, so browsing works offline.
- **Offline drives:** assets on an unplugged drive stay browsable and searchable through the cache; they are marked offline rather than missing. This is already distinguished in the scanner, which does not treat an unavailable root as a move.
- **Scale:** episodes of up to about 1,000 source files; the library grows to tens of thousands of assets over time. SQLite with FTS5 and a local vector index is expected to be enough; measure before changing.
- Timeline files reference original paths, so the drive must be connected when Resolve opens the project. Relinking is handled in Resolve.

## 7. Contracts (versioned)

| Object | Owner | Content |
|---|---|---|
| Asset | UVA | ID, kind (video/audio/image), source path and drive, provenance (import, stock with license, recording, generated), technical metadata, status per stage |
| Clip | UVA | asset ID, in/out (ms), reason or score, short description |
| Transcript | UVA | normalized JSON (schema 1.1 today) |
| Shot | UVA | asset ID, in/out, keyframe, description, tags, quality scores |
| Asset request | UVA | description, duration, accepted sources, status, linked assets |
| Episode / context pack | VPS | brief, series, decisions, summaries, used clips |
| Edit plan | VPS | tracks of clips (asset ID + in/out), text, music, voice-over, notes |
| Timeline export | VPS | OTIO with plain file paths, generated from the edit plan (D11) |

## 8. Local model candidates (to evaluate, D1)

Every choice is to be measured the way iteration 005 measured VAD and DTW: a small benchmark with known answers, judged by worst cases as well as the median.

- **Speech:** Whisper.cpp (in use), with VAD and DTW.
- **Shot detection:** FFmpeg scene score (chosen in iteration 020; no extra dependency).
- **Visual descriptions:** Qwen2.5-VL 3B through llama.cpp (D12, iteration 021). Benchmarked against SmolVLM2 2.2B, Gemma 3 4B and Moondream2.
- **Embeddings** (iteration 026, int8 ONNX without PyTorch):
  - text: multilingual-e5-small, for speech and shot descriptions;
  - images: CLIP B/32 frames, searched with multilingual CLIP text (Ukrainian queries land in the image space). CLIP L/14 groups alternatives and scores aesthetics (024).
- **Vector index:** none yet. Vectors are float16 columns in the catalog, compared with numpy on each query (10–20 ms for the dev library). A SQLite extension such as sqlite-vec when libraries grow to hundreds of thousands of moments.
- **Quality scores:** classic measures first (iteration 022: phase-correlation movement and shake, Laplacian sharpness, brightness, loudness with numpy); then an aesthetic model on CLIP, calibrated on the user's own 👍/👎 ratings.

## 9. Roadmap

Phases 1–2 of the original roadmap are complete: a stable core with migrations, backups and logging, and full transcription with search, export, language detection, VAD and DTW. The old phases 3–6 are replaced by the phases below. The ordering puts an end-to-end **thin slice** early (phase 5): it proves the contracts and the Resolve import with transcripts alone, before investing in visual analysis.

### Phase 3 — Service foundation (UVA)
- [ ] Generalize `Video` into assets of kind video, audio and image, with provenance.
- [ ] Unified `jobs` table (type, asset, stage, status, progress, attempts, error) replacing per-type status columns.
- [ ] Background worker that processes a configurable per-asset pipeline, scheduling heavy reads per physical drive.
- [ ] SSD cache with proxies, thumbnails and filmstrips; offline-drive status.
- [ ] Inbox (watch) folders for automatic import.
- [ ] HTTP API v1 (FastAPI): assets, jobs (create, retry, cancel), search, health.
- [ ] `--json` output for CLI commands.

### Phase 4 — Library UI v1 (VPS repository, Library section)
- [ ] App shell on localhost talking to the UVA API.
- [ ] Sources: add folders, scan, drive status.
- [ ] Processing: stages, progress, errors with messages, retry, cancel, logs by run ID.
- [ ] Browse and filter; asset view with proxy player, transcript and keyframes.
- [ ] Transcript search with jump-to-time.

### Phase 5 — Thin slice to DaVinci (both)
- [x] UVA MCP server: search clips, get asset, get transcript range (`uva mcp`, iteration 017; works in Codex and Antigravity).
- [x] VPS: episode workspace, edit plan model with a validating tool, OTIO export (`video-production-studio/server`, `studio mcp`, iteration 018).
- [x] Verify which timeline format the free Resolve imports reliably: OTIO with plain paths (D11, iteration 016). Scripting the free Resolve is not tested yet.
- [x] First episode assembled by a subscription agent from transcripts only; measure the tokens used (iteration 019: Codex and Antigravity; about 4–4.5k tokens of tool definitions and results per episode).

### Phase 6 — Understanding video (UVA)
- [x] Shot detection and keyframes (iteration 020: FFmpeg scene detection on the proxy; iteration 022: long takes split where the camera turns to something new).
- [x] Local visual descriptions and tags per shot (iteration 023, Qwen2.5-VL 3B) and photos; technical quality profile per second (iteration 022: movement, shake, sharpness, brightness, loudness).
- [x] Locally generated summaries per asset: what is seen and what is said (iteration 027, Qwen2.5-VL 3B as text). Per shot group or occasion: still to do.
- [ ] Aesthetic score (CLIP-based) and the user's 👍/👎 ratings of keyframes, to measure which signals match the user's taste.
- [x] Best take: each shot ranked among its alternatives with reasons (steadiness first; the user's comparisons outweigh signals); shown to the agent and in the UI; plan warnings for worse takes (iteration 025).
- [x] Multilingual text and image embeddings; hybrid search (keyword + semantic) over transcripts and shots (iteration 026).
- [ ] Translate queries to English locally before search by meaning (Opus-MT uk→en, ONNX), searching with both the original and the translation. Found after 026: one Ukrainian word is often ambiguous or weak for the small models. "Міст" reads as "cities" (the genitive of "місто") and finds the night city, while "червоний міст", "мостик" or "bridge" find the bridge. English descriptions against short Ukrainian queries score 0.77–0.80 for nearly every shot, while "bridge" scores 0.85 against 0.80. bge-m3 (about 570 MB) is the alternative for descriptions only.
- [x] Benchmarks for model choices: vision model (iteration 021). Embedding models checked on nine queries only (026); a benchmark with known answers is still to do.

### Phase 7 — Studio v1 (VPS)
- [x] Series and episodes; context packs; used-clip tracking.
- [x] Selects and collections; timeline preview in the UI.
- [x] Refinement loop: the agent revises the edit plan; the export is regenerated.

### Phase 8 — Projects (both, D14)
- [x] UVA: projects bounded by folders and files; search, browse and MCP tools scoped to a project (036).
- [x] Studio: episodes and collections belong to a project; a project may belong to a series; existing data migrated (037).
- [x] Work only in projects: folders are sources, the whole library and the series' footage are places to add files from (038–039).
- [x] Removing a project or folder removes its files from the library unless another project or an episode needs them (040).
- [x] The agent sees the pacing of earlier episodes (chosen reference episodes were dropped with the user); an agent run through a project, including an intro from the series' footage (041).

### Phase 9 — Library organization (both, D16, D18)
- [x] Quick and full analysis levels: quick for every file; full only after a project's "Analyze fully" (then for its later files too), with job priority and progress in Folders (043).
- [x] Select many files in Library (checkbox, Shift-range, all matching the filter) and act on them: add or remove user tags, a note, add to or remove from the project (044).
- [x] Library and Search source "Series material": every file of the series' projects, filterable by project (044).
- [x] User tags on files: filter, search, shown to the agent (`list_assets(tag=…)`, `get_asset`) (044).
- [x] Places from GPS (offline reverse geocoding); place on cards, filter and search; agent sees it; approximate place for files without GPS from files filmed nearby in time; set a place by hand for selected files (045).
- [x] Library browses the project's real subfolders; saved filters (046).

### Phase 10 — Studio editing (both, D19)
- [x] Play the timeline in the episode page from the proxies (two alternating video elements, voice-over in sync), with a playhead, seeking and keys.
- [x] The user's edits: a plan-saving API with the same checks and versions marked as the user's; delete, reorder, trim with handles, frame steps and the audio waveform (UVA peaks for a time range); voice-over warnings and shifting.
- [x] Replace a clip with similar ones: UVA shots similar to a time range (CLIP), tiers same occasion → project (default) → series → library; for speech, the same words or meaning.
- [x] Insert a clip between two, from search (text, tags, place, similar to a neighbour), with Quick Look in the pickers.

- [x] The timeline editor (054–055): a full-width timeline, dialogs, browsing the library, undo and redo, clips' waveforms on A1.
- [x] Audio tracks A2+ with extract audio and per-track mute and volume (D20, iteration 056).
- [x] Video tracks V2+ for overlays (D20, iteration 057).

### Phase 11 — Series opening (both, D17)
_Removed in 077 (D23): the opening project, opening file and "With opening" are gone; the music analysis stays._
- [x] Music analysis in UVA: tempo and beat times of audio files (offline, free; library chosen at the start of the phase with the user); a compact tool for the agent; plan warnings for cuts off the beat.
- [x] The series' opening project (a project of kind "series opening", created from the series page, at most one per series) and the opening file chosen from its videos. Its episodes are left out of the series' used footage, repeat warnings and pacing.
- [x] "With opening" per episode (off by default); the export puts the opening file first.
- [x] If needed: add single files to a project by path, for candidates spread over many folders (done in 076).

### Phase 12 — Chat in the app (VPS, D15)
- [x] Spike: run `codex exec` with the uva and studio MCP servers from the studio backend; stream the answer; resume a conversation.
- [x] A chat panel on the episode page (project and episode known), with tool permissions limited to our MCP servers (064–066; Codex's `apply_patch` has no switch in 0.179, the read-only sandbox rejects it). The agents' own apps remain the main way.

### Phase 13 — Episodes without the agent (VPS, D22)
- [x] Create an episode in the UI: "New episode" in the project's Studio (title, brief; the series comes from the project); rename and delete an episode.
- [x] Plans may be empty: the backend accepts a user plan with no clips (warnings, not errors), `get_episode` and the agent handle it, export says that clips are needed.
- [x] The episode page opens the editor on an empty timeline when there is no plan; the media panel's Append, Insert and Overwrite work on an empty V1; audio and overlay tracks can be added first; the first save makes version 1 (the user's).
- [x] An agent continues a plan the user started, and the user continues the agent's, checked with a real Codex turn in the Chat tab (071).

### Phase 14 — Editor improvements (VPS, from the user's notes after phase 13)
The user's `bugs-ideas.txt` (2026-12-25). Planned with the user in 072: 072–078.
- [x] Sound of V2+ clips heard and exported like V1's, shown as the clip's linked sound (CapCut-like, D20 refined in 073); moving clips between V1 and V2+; Extract audio uses a free A track or a new one.
- [x] Add whole files or any part of them (not only one detected shot) in Insert, Replace, Overwrite and Append (072: the Length switch).
- [x] Project sources: add single files (phase 11's deferred item) and pick files or folders in a dialog instead of typing paths (076: `POST /projects/{p}/files`, `GET /browse`).
- [x] Volume in dB per clip and per track (A1 too), with the waveform following it (074: −40 to +12 dB, Web Audio above 0 dB).
- [x] Overlay size and position on V2+ (scale and place a picture-in-picture), in the player and the OTIO export (075: presets, drag and corner in the player; the box in OTIO metadata, which Resolve does not apply).
- [x] Remove the series opening (077, D23): the opening project, opening file, "With opening" and its export are gone; old opening projects become independent projects. The series ident (a title template and a sting added as ordinary clips) comes in phase 15.
- [x] UX: a visible track target (what clicking V1/V2/A2 does; 073 tooltips), automatic reload when the agent saves instead of "Refresh plan" (078: polling, load or keep the user's edits).

### Phase 15 — Titles and the series ident with Remotion (VPS, D21, D23)
- [x] Set up Remotion and render transparent PNG and ProRes 4444 locally (079). PNG is used for static titles and MOV for animation (083).
- [x] Checked PNG and MOV transparency and playback in free Resolve using the 079 samples (100): both keep transparency on V2 over V1 and the MOV plays smoothly; PNG for stills and MOV for animation stay.
- [x] Titles on the timeline: a title is a clip on V2+ (template, text, style, at, length) like an overlay; the plan stores it, the agent sets it through `studio mcp` (template, text, time only; keep tool definitions within the 5,500-character limit), and the editor's player shows it with `@remotion/player` in sync.
- [x] Templates as React components shared by the player and the renderer: the series ident's title first, then place and caption. The series page sets the ident template's style (font from a local file, size, colours, position, duration, animation) with a preview, and chooses the sting audio file.
- [x] "Add series ident" in the editor (and for the agent): the title at the playhead on V2 with the episode's title as text, and the sting on a free A track, as ordinary clips.
- [x] Export: render each title (cached by template, text and style) and place it on its track at its time (OTIO, D11). Warn when the text does not fit.
- [x] Titles inside an episode (a place, a caption), with the place proposed from GPS.


### Phase 16 — Filling gaps (both)
- [x] The user's editor feedback (2026-12-25): overlays dragged in the picture without the browser's image drag, transparent letterbox over a black canvas, files added by hand listed in Folders (086); default tracks instead of click-to-target and V1's sound inside its clips (087, D24); the length rule of D24 instead of the switch, audio files in the media panel, trim applied on the dialog's Save (088).
- [x] Text styling (089, D25): a series style per title template (ident, place, caption), per-title overrides in the editor (size, colours, font, animation, design of the accent, position by dragging in the picture), six designs and five animation presets.
- [x] Asset requests created by the agent for a project and shown in the UI (090: stored in UVA and created, listed and resolved through `studio mcp`; 091: the Requests page in the project).
- [x] Free stock providers with license and attribution tracking (093: Wikimedia Commons and Openverse, no API key; only CC0, public domain, CC BY and CC BY-SA; `stock_licences` stores provider, creator, licence, source and ready attribution; downloads join the project and fulfil a request; episode credits in the UI and `list_credits`).
- [x] Record requests fulfilled through the inbox folder, with automatic linking to the request and its project (092: a folder named by the request's 8-character inbox code or full ID inside a watched inbox source).
- [x] Stock offers inside a request in the UI (094: Find stock with a prefilled query and type filter, previews, licence and source link; Add to library downloads the file into the project and fulfils the request).
- [x] More text effects and optional icons (095: fade is pure opacity; designs quotes, outline, glow and corner brackets; animations drop, pop, wipe, blur and letters; an optional icon before the text — location pin, dot, clock, calendar, camera, music, heart, star, flag).
- [ ] Locally generated voice-over and music (later; free models only).

### Phase 17 — Production readiness and deeper integration
- [x] Reading the final edit back to record usage (097): the OTIO exported from Resolve is imported into the episode (`POST /episodes/{id}/final`, `studio record-final`, the episode page); the episode's used clips, repeat warnings and file removal then follow the final edit. Resolve scripting: not available in free Resolve since 21.1 (checked in 096). 100: a real Resolve export was read back; the recorded edit lists picture files once and counts a photo overlay's converted clip as its library photo.
- [x] Cache limits (098): UVA `UVA_CACHE_MAX_BYTES` (20 GB) evicts the least recently used proxies and audio in the worker (`uva cache show|prune|rebuild`); the studio prunes `_title_cache/` (2 GB), `_still_cache/` (512 MB) and `_pip_cache/` (4 GB, 108) after export.
- [x] Releases and recovery documentation (099, no deployment: a local project): version `1.0.0` and tag `v1.0.0` in both repositories, `CHANGELOG.md` in both, `docs/recovery.md`, workspace README.
- [x] PiP for Resolve: the marker with the ready values and the same values in the editor were done in 096 ("PiP: Zoom 0.35 · X +566 · Y −319 (1080p) · X +1133 · Y −637 (4K)"); both 1080p and 4K values are given. 100: the user confirmed that Resolve imports the clip markers.

### Phase 18 — Vertical video and UI order (VPS; planned with the user on 2026-12-27)
- [x] 101 — shadcn controls: add Select, Checkbox and ToggleGroup to `src/components/ui/` and replace the 18 native `<select>` elements in 10 files, the 3 checkboxes and the hand-made "Look in" switch; tests updated. New UI in this phase uses these components.
- [x] 102 — Episode format (D26): `width` and `height` in the episode only, default 1920×1080; presets 16:9 1920×1080, 9:16 1080×1920, 1:1 1080×1080, 4:5 1080×1350, 16:9 4K 3840×2160, 9:16 4K 2160×3840; chosen on the episode page; the agent sees it in `get_episode` (no new tool parameters).
- [x] 103 — Frame in the editor: the player shows the episode's frame (black around the picture, as in Resolve); overlay and title dragging use fractions of that frame; title previews (editor) use the Remotion Player at the frame size; title fonts and spacing scale from a 1080 short side so a vertical title is not too large. The series page's preview keeps 16:9 (it has no episode).
- [x] 104 — Frame in the export: titles render at the episode's width×height (the size is part of the cache key); PiP values for Resolve use the episode's frame pixels; the OTIO carries the frame size in its timeline metadata, and the agent's export answer names the size to type in Resolve's Load OTIO window. 106 checks what free Resolve reads. Also fixed in 104: 103 imported `lib/frame` with the UI alias, which broke every real title render; the import is relative now.
- [x] 105 — Previews on the Folders page: "Added by hand" rows show a thumbnail or a kind icon (video, photo, audio); the "Browse…" picker on that page shows icons by kind for files instead of one generic file icon.
- [x] 106 — Manual checks in Resolve (a vertical episode: frame, titles, PiP) and phase close. Results: Resolve keeps the project's size (type 1080×1920 in the Load OTIO window; the OTIO metadata is information only); a still PNG title came in offline, so titles are always MOV now; a MOV title appears at the preview's size. **Open defect:** on a vertical timeline Resolve does not place a PiP at the marker's frame pixels (checked by hand; no formula settled) — a follow-up iteration calibrates it or exports the PiP as a composited overlay file.

### Phase 19 — PiP in Resolve, then library gaps (proposed 2026-12-28)
- [x] 107 — The PiP box takes the picture's own shape: the overlay's selection box is the picture fitted inside a `scale`-sized cell of the episode frame, so a horizontal video in a vertical frame is dragged as a band with no black edges.
- [x] 108 — The PiP comes as a frame-sized transparent overlay file (ProRes 4444 at the episode's size, the picture in its box, the rest clear), so Resolve needs no Inspector values and the old marker defect no longer applies.
- [x] 109 — Summaries per occasion: one line per day in a place, made from the files' descriptions and speech, read first by the agent (`uva occasions`, `GET /api/v1/occasions`, MCP `list_occasions`).
- [x] 110 — Photos keep their EXIF date and place (ExifTool) and are found by search by meaning (E5 of the photo's description).
- [x] 111 — Quieter warnings where the brief allows repeats: when the brief has a sentence about repeats that does not refuse them (Ukrainian or English), the repeat and better-take warnings are left out; a brief that refuses repeats ("без повтору кадрів") or says nothing keeps them.

### Phase 20 — Small code tasks (proposed with the user on 2026-12-30)
- [x] 112 — Collections are locked while one process changes them: adding, removing, moving and deleting take a non-blocking file lock; another process gets 409 and can retry.
- [x] 113 — Photos in search: a CLIP picture vector for photos (CLIP B/32 of the thumbnail, migration 0028), so they are ranked with shots by the `picture` signal (log 113).
- [x] 114 — Translate Ukrainian queries to English locally before search by meaning (Opus-MT uk-en int8 ONNX, ~117 MB); search with both the original and the translation (log 114).
- [x] 115 — Search checks and thresholds: a fixed list of queries with expected files, used to re-check search and alternative thresholds (`benchmarks/search_checks.py`, 5 visual queries, 5/5 pass; thresholds unchanged; log 115).
- [x] 116 — A file's summary covers every scene, not only the first (one short phrase per shot, joined in order with "then"; log 116).

## 10. Future ideas

- People recognition with user-provided labels, local free models only (D8).
- Speaker diarization (who speaks when), if a free local model is good enough for Ukrainian.
- OCR of on-screen text in frames.
- Automatic chapters and highlight suggestions per asset.
- Music analysis (tempo, mood) for the soundtrack.
- A desktop wrapper (for example Tauri) around the localhost app.

## 11. Open questions

- Which agents will actually be used, and does each support MCP well enough? Codex and Antigravity (free tiers) both run `uva mcp` (iteration 017); check each new agent. The fallback is the CLI with `--json` output and the workspace files.
- ~~OTIO or FCPXML for the free Resolve version~~ — decided: OTIO with plain paths (D11).
- ~~Whether the free Resolve's scripting is usable~~ — since Resolve 21.1 external and Python scripting are Studio only; free keeps Lua in the Console (096), so timelines stay files (D11).
- Which local vision model gives useful descriptions in reasonable time on this machine: decide in phase 6 with a benchmark.
- ~~How much SSD space the cache may use; a limit and eviction policy are needed.~~ — decided in 098: 20 GB by default (`UVA_CACHE_MAX_BYTES`); least recently used proxies and audio go first.
