# SideStore Auto-Updater (`apps.json`)

Personligt SideStore/AltStore JSON-feed, der automatisk henter nyeste `.ipa`-releases fra udvalgte GitHub-repos hver 6. time via GitHub Actions.

## Opsætning (3 trin)
1. Opret et nyt **public** GitHub-repo (f.eks. `sidestore-source`).
2. Push denne mappe dertil:
   ```bash
   git init -b main
   git add .
   git commit -m "Initial SideStore source"
   git remote add origin https://github.com/<DIT-BRUGERNAVN>/sidestore-source.git
   git push -u origin main
   ```
3. Gå til repoets **Settings → Pages** → vælg **Deploy from a branch** → `main` / `/ (root)` → **Save**.

## Tilføj i SideStore / LiveContainer
Brug denne URL som source inde i SideStore → *Sources* → `+`:
```text
https://<DIT-BRUGERNAVN>.github.io/sidestore-source/apps.json
```

## Tilføj flere apps
Tilføj et nyt objekt i [`sources.json`](sources.json) med `repo` (`owner/repo`), `assetName` (eksakt `.ipa`-filnavn eller udelad for auto-match), `name` og `bundleIdentifier`. GitHub Action genbygger automatisk `apps.json` ved push.
