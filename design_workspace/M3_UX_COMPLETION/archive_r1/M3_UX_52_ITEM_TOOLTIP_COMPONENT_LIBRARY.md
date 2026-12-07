# M3_UX_52 — Local HTML Gallery & JSON Manifests Guide

> **Owner:** `gallery-docs` (`#83`)  
> **Deliverables:** `asset_workspace/m3_ux/gallery/index.html` + `asset_workspace/m3_ux/manifests/{production_backlog,production_status,qa_results}.json`

## 1. Self-Contained Local HTML Gallery
- **Path:** `asset_workspace/m3_ux/gallery/index.html`
- **Zero External CDNs:** 100% inline CSS and JavaScript; opens directly via `file://` in any modern browser.
- **Features:**
  - **201 Indexed Entries**: 40 3D weapons, 28 2D weapon fallbacks, 14 3D characters, 1 `umbrakin_female` profile, 16 3D armor sets, 23 unblocked UI PNGs, 39 skill icons/overlays, 38 VIS-10 tooltip PNGs, and 2 `BLOCKED` full-layout placeholders.
  - **Category Filter & QA/Gate Filter**: Filter by Domain A–F / VIS-10 / `BLOCKED` and by `INTERNAL_QA_PASSED`, `AWAITING_OWNER_ACCEPTANCE`, `CLIENT_TEST_PENDING`, or `BLOCKED`.
  - **Multi-View Lightbox**: Click any asset card to inspect full-resolution `pixelated` renders and switch between `three_quarter`, `front`, `back`, `left`, `right`, `transparent`, `icon`, `equipped`, `uv`, and isolated armor `piece_*` views.

## 2. JSON Manifests (`asset_workspace/m3_ux/manifests/`)
- `production_backlog.json`: Complete item-level inventory with exact tri counts, cuboid counts, QA scores, render paths, and status separation.
- `production_status.json`: High-level gate state (`M3_UX_S0_COMPLETE_AWAITING_OWNER_ACCEPTANCE`), Blender lock (`RELEASED`), aggregate totals, and `UX-S1..UX-S4: NOT_GRANTED`.
- `qa_results.json`: Batch-by-batch `AGENT-07` Visual QA scores and `AGENT-08` Tech QA validation records linked to board messages `#47–#81`.
