# How this repo works

```
mackcoder/
├── README.md          ← what your profile shows (GENERATED, don't edit by hand)
├── ACTIVE_README      ← name of the version currently shown
├── switch.py          ← picks a version and writes README.md
├── versions/
│   ├── v0-original/   ← your old README
│   ├── v1-terkelg/    ← each version: README.md + its own assets/scripts
│   ├── v2-andrew6rant/
│   ├── v3-supuna97/
│   ├── v4-chavi362/
│   └── v5-guilyx/
└── .github/workflows/
    ├── switch-readme.yml   ← switch from the browser
    └── neofetch.yml        ← keeps v2's card updated daily
```

## Switch the profile README

**From the browser:** Actions tab → **switch-readme** → **Run workflow** → pick a version → Run.
**From your PC:** `python switch.py v3-supuna97`, then commit and push `README.md` and `ACTIVE_README`.
List versions (active one marked with `*`): `python switch.py`

## Edit or add a version

- Edit `versions/<name>/README.md` (write paths relative to that folder, e.g. `assets/x.svg`), then switch to it again.
- New version: create `versions/v6-whatever/README.md` (+ assets) and add `v6-whatever` to the `options` list in `.github/workflows/switch-readme.yml`.

## One-time setup

Settings → Actions → General → Workflow permissions → **Read and write permissions** → Save.
(Both workflows need it to commit. Run **update-neofetch** once before showing v2.)
