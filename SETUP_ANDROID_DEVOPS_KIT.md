# Install the Pipeline-Generic-Android pipeline into another Gradle repo

This repository **is** the template. You merge **infrastructure only** into your app’s root so `.github/workflows/` and `.cursor/rules/` sit next to **`settings.gradle.kts`** and your **`app/`** (or primary) module.

## Step 1 — Copy from Pipeline-Generic-Android

On your machine, have a clone of **Pipeline-Generic-Android** (this repo or your fork) at `TEMPLATE_ROOT`. Open a terminal **in your app’s repository root** (Gradle root).

**Recommended — copy only known paths** (avoids overwriting your **`app/src`** accidentally):

```bash
TEMPLATE_ROOT="/absolute/path/to/Pipeline-Generic-Android"

rsync -a "$TEMPLATE_ROOT/.cursor/" "./.cursor/"
rsync -a "$TEMPLATE_ROOT/.github/" "./.github/"
rsync -a "$TEMPLATE_ROOT/.semgrep/" "./.semgrep/"
rsync -a "$TEMPLATE_ROOT/config/" "./config/"
cp "$TEMPLATE_ROOT/GITIGNORE_APPEND.txt" \
   "$TEMPLATE_ROOT/CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt" \
   "$TEMPLATE_ROOT/CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt" \
   "$TEMPLATE_ROOT/CURSOR_ANDROID_DEVOPS_REUSE.md" \
   "$TEMPLATE_ROOT/SETUP_ANDROID_DEVOPS_KIT.md" \
   ./
```

**Finder:** open **Pipeline-Generic-Android**, copy the folders and files above into your app root and merge when prompted.

**Then:** append any lines from **`GITIGNORE_APPEND.txt`** that are not already in your app’s **`.gitignore`**.

### Single root `.github/` tree

GitHub Actions only loads **`.github/` at the repository root**. If you ever merged from a zip that included a nested kit folder next to root workflows, **delete** the nested copy after root files are complete.

## Step 2 — Cursor Agent (bootstrap)

1. Open your **app** repository root in Cursor.
2. Open **`CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt`**.
3. Copy from the line after the first separator through **`END BOOTSTRAP`**.
4. Paste into **Cursor → Agent**. If you already have an **empty** remote, paste its **HTTPS or SSH clone URL** in the same message so the agent can run `git remote` + `git push`.

**One-shot alternative:** use **`CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt`** (fill in **TEMPLATE_ROOT** and optional **TARGET_REMOTE_URL**).

If the agent stops early, use the **Continue** block in the bootstrap prompt file.

## Remote (minimal steps for you)

1. Create an **empty** repository on GitHub (or your host); copy its **clone URL**.
2. Paste that URL when the agent asks (or include it in the apply-template prompt).
3. The agent should run `git remote add` / `set-url` and `git push -u` for you. If push fails, fix authentication, then ask the agent to **retry**.

## After bootstrap

- Configure **release signing** and optional **Play** upload when you need store releases (see **`README.md`**).
- Install CI Debug APKs using **`android-ci-artifact-apk.mdc`**.

## Maintainers

When you change workflows or rules in **Pipeline-Generic-Android**, downstream apps only pick up updates when someone re-copies or merges those paths again.
