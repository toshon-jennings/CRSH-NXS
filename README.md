# CRSH-NXS

CRSH-NXS is a central registry and federation directory for **city crash-risk engines** — localized mapping dashboards built by forking the [PHLCRSH-V2](https://github.com/toshon-jennings/PHLCRSH-V2) template. It lets you browse registered city instances, explore the federation network, and register a new city engine.

Live at: [https://toshon-jennings.github.io/CRSH-NXS/](https://toshon-jennings.github.io/CRSH-NXS/)

## What it is

Each registered "node" is a city's crash risk mapping engine — a dashboard that tracks road segments, KSI (killed or seriously injured) incidents, and street-safety data for that city. CRSH-NXS aggregates them into a single browsable federation:

- **Federation Map** — an interactive network view of every registered city engine. Hover a dot to identify it; click to launch its engine.
- **Federated Directory** — searchable, filterable cards for every city engine, with live stats, maintainer info, and direct links to launch the engine or view its source repo.
- **Road Log** — a milestone feed of platform deploys, new registrations, and feature updates.
- **Register Engine** — add your own city engine to the registry (saved to your browser session) and submit a pull request to make it permanent.
- **Light/dark theme**, persisted to your browser.

## Getting started for visitors

No setup required — just open the live site. You can:

1. **Browse engines** — search by city, engine name, or region; filter by online/offline status.
2. **Launch an engine** — click any card or map dot to open that city's crash risk dashboard in a new tab.
3. **Register a city** — click **Register Engine**, fill out the form, and submit. The engine appears in your session immediately. To list it permanently in the global directory, submit a pull request adding your engine config to `src/App.jsx`.

## Building a city engine

1. **Fork the repository** — fork the PHLCRSH-V2 mapping template to your GitHub workspace.
2. **Customize city data** — replace Philadelphia's geographic layers, crash GeoParquet files, canopy boundaries, and filters with your local city data.
3. **Register on CRSH-NXS** — add your engine via the **Register Engine** form, then submit a PR to finalize it.

## Development

```bash
npm install     # install dependencies
npm run dev     # start dev server (http://localhost:5180/CRSH-NXS/)
npm run build   # production build to dist/
npm run lint    # run oxlint
```

Note: the app is served from the `/CRSH-NXS/` base path (for GitHub Pages), so local preview must be visited at `/CRSH-NXS/`.

## Tech stack

- React 19 + Vite 8
- No backend — fully static, GitHub Pages
- Data persistence: `localStorage` only (session-scoped registrations)
- Plain CSS with custom-property theme tokens
