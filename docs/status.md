# Status — start here

The handoff between chats. A new chat reads this file instead of earlier conversations or the whole iteration log. Update it at the end of every iteration; rewrite "Next phase" when a phase ends.

- **Updated:** 2026-12-18, after iteration 027.
- **Done:** phases 1–6. Phase 6 leftovers are listed under "Open items".
- **Next:** phase 7, Studio v1. Next iteration number: **028**.

## Where things are

| What | State |
|---|---|
| Branches | Iterations 020–027 are an unmerged chain in both code repositories (`iteration-020-shots` → … → `iteration-027-summaries`). The user merges them; ask before starting 028 whether to branch from `main` or from `iteration-027-summaries`. |
| UVA | Library engine: assets, jobs pipeline (metadata, proxy, audio, thumbnails, shots, describe, summary, transcription), HTTP API, `uva mcp`. 513 tests. |
| VPS UI | Pages: Sources, Processing, Library, Asset, Search (by meaning and exact words), Taste (`/rate`). No episode pages yet. 49 tests. |
| VPS `server/` | Studio backend from 018/019: episodes as files (`episode.json`, `plan.json`, `exports/*.otio`), edit plan checks (mid-speech cuts, shaky parts, worse takes), OTIO export (D11), `studio mcp` (create_episode, list_episodes, get_episode, save_edit_plan, export_timeline). 30 tests. |
| Agents | Codex and Antigravity (free tiers) use `uva mcp` and `studio mcp`. |

## Running it

- Dev library (never the real `data/analyzer.db`): `source universal-video-analyzer/data/dev/env.sh`, check `uva status | grep Database` shows `data/dev/library.db`, then `uva serve` (API on :8765; its worker runs jobs).
- UI: `cd video-production-studio && . ~/.nvm/nvm.sh && nvm use && npx vite --port 5199 --strictPort` → http://localhost:5199.
- After changing UVA code, restart `uva serve`: an old worker fails jobs of new types.
- Installed models (`universal-video-analyzer/data/models/`, not in git):
  - Whisper small and medium, with Silero VAD;
  - `vision/qwen25vl3b` (descriptions and summaries, through llama-server);
  - `aesthetic/` (CLIP B/32 and L/14 with LAION heads);
  - `text/` (multilingual E5 small, multilingual CLIP text).

  Ask the user before downloading anything new, and delete models that lose a comparison.

## Next phase: 7 — Studio v1

From `vision.md` section 9 (workflow in section 4, "Produce an episode"; token rules in section 5):
- Series and episodes; context packs; used-clip tracking.
- Selects and collections; timeline preview in the UI.
- Refinement loop: the agent revises the edit plan; the export is regenerated.

Starting points:
- `video-production-studio/server/README.md` (episodes, plan format, MCP tools);
- iteration logs 018 (studio backend) and 019 (first episode built by agents: token use, what the agents did badly).

The UI has no studio pages yet, so phase 7 likely means a UI ↔ studio API. The studio backend has no HTTP API today. That is new work: propose the plan and the iterations to the user before coding.

## Open items (not in phase 7)

- Query translation uk→en for search by meaning: "міст" reads as "cities" (vision, phase 6 roadmap; log 026).
- Summaries per occasion (day or place); multi-shot summaries often cover only the first scene (log 027).
- Thresholds for alternatives and search are rough; re-check them as the user's marks grow (logs 025, 026).
- Photos: no EXIF GPS or date, no ranking, not found by search by meaning.
- From 019: the studio's tool definitions are large (about 4.4k characters); Antigravity keeps old MCP servers running after code changes.
- Whether the free Resolve can be scripted.
