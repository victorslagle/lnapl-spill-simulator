# Deploying to GitHub

The folder is ready to push as it is: the built pages sit at the top level, so GitHub Pages can serve it with no build step. Total size about 15 MB, largest file about 3 MB (GitHub's limit is 100 MB per file).

## 1. One-time setup

1. Create a GitHub account at github.com (a personal account is enough. Student benefits are at education.github.com).
2. Install Git (git-scm.com) or GitHub Desktop (desktop.github.com).
3. Set your name and email once:
   ```
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

## 2. Create the repository

1. On GitHub: New repository, name `lnapl-spill-simulator`, Public (Pages on a free account needs a public repository), no README (this folder has one).
2. In this folder:
   ```
   git init -b main
   git add .
   git commit -m "LNAPL Spill Simulator v1.29 with the Bemidji case study"
   git remote add origin https://github.com/YOUR-USERNAME/lnapl-spill-simulator.git
   git push -u origin main
   ```
   With GitHub Desktop: File, Add local repository, choose this folder, Publish repository.

## 3. Turn on GitHub Pages

1. Repository Settings, Pages.
2. Source: Deploy from a branch. Branch: `main`, folder `/ (root)`. Save.
3. After a minute or two the site is at `https://YOUR-USERNAME.github.io/lnapl-spill-simulator/`. `index.html` is the simulator, `docs.html` and `results.html` are linked from it.

The `.nojekyll` file tells Pages to serve the files as they are.

## 4. Updating

1. Edit a `*_template.html` file, the solver or the data.
2. Rebuild: `python build_pages.py` (and the other build steps in the README if their inputs changed).
3. Check the pages locally, then:
   ```
   git add -A
   git commit -m "Short description of the change"
   git push
   ```
   Pages updates within a few minutes.

## 5. Decide before making it public

- License: done. MIT for the code (`LICENSE`), CC BY 4.0 for the text and figures, third-party notices in `NOTICE.md`.
- AI notice: done. A banner at the top of every page, in the README and in `NOTICE.md` states that the code is AI-assisted and still needs validation. Remove or reword it only after independent validation.
- Images: done. USGS works are public domain, the 1979 photograph is a USGS photograph.
- Course policy: no public posting policy applies.
- Author: Victor Slagle (LICENSE, README, page footers).

## 6. Later, optional

- A GitHub Action that runs `python bemidji_lnapl.py --verify` and the page checks on every push.
- Releases (tags such as `v1.28`) so a cited version stays fixed.
- Issues for the Planned work list on the model page.
