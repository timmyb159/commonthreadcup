# The Common Thread Cup

Website for The Common Thread Cup (https://commonthreadcup.com), hosted on Netlify.

- `src/build.py` builds every page into `public/` from `src/destinations.json` and `src/site.css`.
- After editing, run `python3 src/build.py` and commit both `src/` and `public/`.
- Netlify publishes `public/` as is (no build step). Votes go to Netlify Forms (form `vote`, on `/vote/`).
- Every push to `main` deploys automatically. Pull requests get a Netlify deploy preview.
