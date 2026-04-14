# Reuse Pipeline-Generic-Android as an Android CI/CD template

This document is the **flat manifest** for humans and agents. The canonical implementation lives in this repository (or your fork): `.github/workflows/android.yml` plus `android-job-*.yml`, `android-release.yml`, Cursor rules under `.cursor/rules/`, `.semgrep/`, and **`config/detekt/`**.

## When you only have a repo URL

| Goal | What to do |
|------|------------|
| **New empty remote** for an app you are about to create or already have locally | Open the **app** folder in Cursor, merge template files (see [SETUP_ANDROID_DEVOPS_KIT.md](SETUP_ANDROID_DEVOPS_KIT.md)), then paste **`CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt`** and include the **clone URL** in chat so the agent runs `git remote` + `git push`. |
| **Existing app repo** (clone URL) | Clone the app, open repo root in Cursor, paste **`CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt`**, fill **TEMPLATE_ROOT** (path to this template clone) and **TARGET_REMOTE_URL** (optional). |
| **Template already copied**; you only need remote + push | Use the **minimal variant** at the bottom of **`CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt`**. |

Agents must follow **`android-devops-remote-agent-must-push.mdc`**: if a URL is pasted, they run `git remote` and `git push` in the terminal; they do not hand off remote setup as “manual only” unless push failed after a real attempt.

## Files to copy into another project

| Path | Role |
|------|------|
| `.cursor/rules/*.mdc` | Cursor agent ordering, CI reference, Git bootstrap, APK artifact instructions |
| `.github/workflows/android.yml` | Orchestrator (`workflow_call` to reusable jobs) |
| `.github/workflows/android-job-*.yml` | Lint, security, Debug APK, tests + coverage |
| `.github/workflows/android-release.yml` | `assembleRelease` + release APK artifact |
| `.github/workflows/android-code-health.yml` | Reports artifact |
| `.github/workflows/codeql-android.yml` | CodeQL after `assembleDebug` |
| `.github/dependabot.yml` | Weekly Actions + Gradle bumps |
| `.github/scripts/` | Code-health scripts (`tech_debt_scan.py`, etc.) |
| `.semgrep/` | Semgrep packs for `android-job-security.yml` |
| `config/detekt/detekt.yml` | detekt baseline config |
| `GITIGNORE_APPEND.txt` | Append to app `.gitignore` |
| `CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt` | Paste after files are in the app repo |
| `CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt` | Paste to copy from template + bootstrap in one go |
| `SETUP_ANDROID_DEVOPS_KIT.md` | Human setup steps |
| This file | Manifest + quick routing |

**Do not copy** this template’s **`app/src`** into another product unless you intend to replace that product’s sources.

## Placeholders to replace

Workflows default to **repo-neutral CI artifact names** (`android-debug-apk`, `android-release-apk`) and standard **debug/release** Gradle variants in this sample. Replace **`com.codeandtheory.pipelinegeneric`**, Gradle tasks, and APK glob paths after copying if your app uses different **`applicationId`**, flavors, or module layout (see **`github-actions-android-ci.mdc`**).

## Copy-paste prompts (short index)

1. **`CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt`** — Template not yet in app repo; supply template path + optional remote URL.
2. **`CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt`** — Files already merged; rewire ids/paths + Git.
3. **Continue** / **minimal** blocks — Inside those `.txt` files for follow-up messages.
