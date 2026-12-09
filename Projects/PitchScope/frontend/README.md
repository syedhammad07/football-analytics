# PitchScope Frontend

React 19 + TypeScript + Vite + Tailwind CSS v4 frontend for exploring players, pitches, tactics, and scouting lists.

## Main parts

- `src/theme/competitionThemes.ts` — colour palettes for all 18 leagues and tournaments (including the white-and-purple Premier League light theme)
- `src/components/PitchCanvas.tsx` — interactive `105m × 68m` SVG shotmap, KDE heatmap, and spatial event map
- `src/components/PassSonarWidget.tsx` — 12-direction Pass Sonar, 5-lane breakdown, `12×8` xT pitch grid, and key-pass/assist arrows
- `src/components/ContextAdjustedPanel.tsx` — raw vs `PAdj` defending and `Drawing`/`Leading`/`Trailing` splits
- `src/components/MatchStoryModal.tsx` — match xG race, dual-team shotmap, and team passing networks
- `src/components/BestXIWorkspace.tsx` — vertical formation pitch (`4-3-3`, `4-2-3-1`, `3-4-2-1`)
- `src/components/ScoutingWorkspace.tsx` & `ScatterWorkspace.tsx` — K-Means clusters, transfer recommender, and 2D scatter explorer
- `src/components/TeamWorkspace.tsx` — squad depth matrix and recruitment gaps
- `src/components/WatchlistDrawer.tsx` & `ScoutingCardModal.tsx` — saved watchlist drawer and `1200×675` PNG scouting card exporter

## Running it

```bash
npm install
npm run dev      # http://127.0.0.1:5173 (proxies /api to :8000)
npm run build
```
