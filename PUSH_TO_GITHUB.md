# Push this project to GitHub (2 minutes)

Your code + 18-commit history are ready in this folder: `Desktop\rag+eval`.
GitHub CLI (`gh`) may not be installed yet, so here are both ways.

## Option A — GitHub CLI (after install, one login)

```powershell
cd "$env:USERPROFILE\Desktop\rag+eval"
# Portable gh is already on this machine at:
$gh = "$env:LOCALAPPDATA\Temp\opencode\gh\bin\gh.exe"
& $gh auth login         # choose GitHub.com → HTTPS → login with browser
& $gh repo create rag-eval --public --source=. --remote=origin --push
```

Note: the winget installer for GitHub CLI failed (needs admin), so a portable
copy was placed at `%LOCALAPPDATA%\Temp\opencode\gh\bin\gh.exe`. If that temp
folder ever gets cleaned, just use Option B below — it works fine.

## Option B — Manual (works today, no install)

1. Go to https://github.com/new and create a repo named **`rag-eval`**.
   - Public, **do NOT** tick "Add a README" (empty repo, avoids conflicts).
2. In PowerShell:

```powershell
cd "$env:USERPROFILE\Desktop\rag+eval"
git remote add origin https://github.com/YOUR_USERNAME/rag-eval.git
git push -u origin main
```

(Replace `YOUR_USERNAME` with your GitHub name. It will ask you to sign in
in the browser on first push.)

## Growing to 400–500 commits — the honest way (important!)

⚠️ Do NOT fake commits (empty commits, `--allow-empty`, bots that spam).
Recruiters and GitHub's abuse systems spot inflated graphs instantly, and a
profile full of empty commits actively hurts your resume.

Instead, this project is designed to grow for real:

| Activity | Commits |
|---|---|
| Add a document to `data/corpus/` + eval questions for it | 2–3 each |
| Add a retrieval tweak (e.g. MMR reranking, query rewriting) | several |
| Add a metric / chart / UI panel | 1–3 each |
| Add tests for new behaviour | 1 each |
| Fix a bug you find by running eval | 1 each |
| Weekly experiments: swap chunk size, weights, rerun eval+RL, commit results | ongoing |

20–30 real commits a week for a few months = 400+ genuine commits that also
make the project better and give you interview stories. The commit messages
already follow Conventional Commits (`feat:`, `fix:`, `docs:`...) — keep that style.

## Starter roadmap (do these first when you return)

1. Run `.\run.ps1`, play with the dashboard (Chat → Evaluate → RL Train).
2. Read `docs/PROJECT_DOCUMENTATION.pdf` — it's your map of everything.
3. Add 3–5 of your own documents to `data/corpus/` + 5 eval questions each.
4. Try `EMBEDDING_MODEL=all-MiniLM-L6-v2` with sentence-transformers.
5. Re-run eval + RL training and commit the improved numbers.
