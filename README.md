# Pipeline-Generic-Android

Sample Android app (**PipelineGenericAndroid**) with GitHub Actions CI/CD aligned to the **Pipeline-Generic** iOS template: reusable jobs, optional **Debug APK** reusable workflow, unit tests with a **JaCoCo** line-coverage gate, **release APK** artifact on qualifying branches, **detekt** / **ktlint** / Android Lint, **CodeQL**, and dependency scanning (**Snyk** when configured).

## App

- **Package / applicationId:** `com.codeandtheory.pipelinegeneric`
- **UI:** Jetpack Compose (“Hello, world!”), mirroring the iOS SwiftUI sample.
- **Release signing (template):** the `release` build type uses the **debug keystore** so CI can produce a signed **APK** without repository secrets. Replace with your release keystore before publishing to Play.

## Template reuse (Cursor + other repos)

| Resource | Purpose |
|----------|---------|
| [SETUP_ANDROID_DEVOPS_KIT.md](SETUP_ANDROID_DEVOPS_KIT.md) | `rsync` paths to merge this pipeline into another Android repo |
| [CURSOR_ANDROID_DEVOPS_REUSE.md](CURSOR_ANDROID_DEVOPS_REUSE.md) | File manifest and “I only have a URL” routing |
| [CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt](CURSOR_ANDROID_DEVOPS_APPLY_TEMPLATE_PROMPT.txt) | One-shot: copy from **TEMPLATE_ROOT** + bootstrap + optional `git push` |
| [CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt](CURSOR_ANDROID_DEVOPS_BOOTSTRAP_PROMPT.txt) | Rewire `applicationId`, artifact names, and Gradle paths after files are merged |
| [GITIGNORE_APPEND.txt](GITIGNORE_APPEND.txt) | Lines to append to a host repo’s `.gitignore` |
| [.cursor/rules/](.cursor/rules/) | Agent playbook, CI reference (`github-actions-android-ci.mdc`), Git bootstrap, APK install runbook |

## Workflows

| Workflow | When | What |
|----------|------|------|
| [Android CI/CD](.github/workflows/android.yml) | `push` / `pull_request` to **`main`**, **`master`**, or **`development`**; **`workflow_dispatch`** | **ktlint** + **detekt** + **Android Lint** → security (**Snyk** when `SNYK_TOKEN` is set) → unit tests (**JaCoCo** line coverage gate, default **80%**) → **release APK** (`assembleRelease`) on **`main`/`master`/`development`** pushes and qualifying PRs; internal signed-release paths reuse the same artifact defaults |
| [Internal release](.github/workflows/internal-release.yml) | **`workflow_dispatch`** only | Signed **dev release APK** (keystore from secrets) → workflow **artifact** → optional **Play Internal App Sharing** → optional **Slack** (workflow webhook) |
| [Android code health](.github/workflows/android-code-health.yml) | Same branches | **detekt** XML + tech-debt + heuristic security reports → artifact **`android-code-health-reports`** |
| [CodeQL Android](.github/workflows/codeql-android.yml) | `main` / `master` push & PR; **weekly** Monday 06:00 UTC | Java/Kotlin analysis after `:app:assembleDebug` |
| [Dependabot](.github/dependabot.yml) | Weekly | PRs for **GitHub Actions** and **Gradle** |

### Reusable workflows (`workflow_call`)

Invoked from [`.github/workflows/android.yml`](.github/workflows/android.yml):

| File | Role |
|------|------|
| [`android-job-lint.yml`](.github/workflows/android-job-lint.yml) | **ktlintCheck**, **detekt**, **`:app:lintDebug`** |
| [`android-job-security.yml`](.github/workflows/android-job-security.yml) | **Snyk** when configured (see workflow; Semgrep/TruffleHog may be disabled) |
| [`android-job-debug-apk.yml`](.github/workflows/android-job-debug-apk.yml) | Reusable **`workflow_call`**: **`:app:assembleDebug`** → default artifact **`android-debug-apk`** (not wired into stock `android.yml`; add a job if you want Debug APKs on every run) |
| [`android-job-test.yml`](.github/workflows/android-job-test.yml) | **`testDebugUnitTest`** + **`jacocoTestReport`** + **`jacocoTestCoverageVerification`** |
| [`android-release.yml`](.github/workflows/android-release.yml) | **`:app:assembleRelease`** → artifact **`android-release-apk`** |
| [`android-job-internal-release.yml`](.github/workflows/android-job-internal-release.yml) | Same job graph as [`internal-release.yml`](.github/workflows/internal-release.yml), exposed as **`workflow_call`** (e.g. from `android.yml`) |

## Repository secrets

### Internal release — [`.github/workflows/internal-release.yml`](.github/workflows/internal-release.yml)

Configure these under **Settings → Secrets and variables → Actions** in the app repository (not in this template repo unless you run the workflow here).

**Repository variable (optional):** `ANDROID_PACKAGE_NAME` — application ID used for Play upload. You can omit it if you always pass **`package_name`** when dispatching the workflow.

| Secret | Required | Purpose |
|--------|----------|---------|
| `RELEASE_KEYSTORE_BASE64` | Yes (for signed build) | Base64-encoded release **`.keystore`** / **`.jks`** file; decoded on the runner before Gradle runs |
| `RELEASE_KEYSTORE_PASSWORD` | Yes | Keystore password |
| `RELEASE_KEY_ALIAS` | Yes | Signing key alias |
| `RELEASE_KEY_PASSWORD` | Yes | Key password (often same as keystore password) |
| `PLAY_SERVICE_ACCOUNT_JSON` | Yes when not using **`dry_run`** | Google Play service account JSON (plain text) for **Internal App Sharing** upload via `r0adkll/upload-google-play` |
| `SLACK_TRIGGER_WEBHOOK_URL` | No | Slack **Workflow Builder** trigger URL; if unset, `.github/scripts/notify_slack_workflow_webhook.sh` logs a notice and skips (include that script when you merge workflows from this template) |

With **`dry_run`** enabled, the workflow still builds and uploads the APK as a workflow artifact but **skips** Play upload and Slack notification, so **`PLAY_SERVICE_ACCOUNT_JSON`** is not required for that path.

Gradle expects the signing env vars shown in the workflow (`RELEASE_KEYSTORE_PATH`, etc.); align **`gradle_task`** / **`artifact_glob`** with your project if they differ from the defaults.

Optional stakeholder email (commented in the workflow): **`RESEND_API_KEY`**, **`STAKEHOLDER_EMAILS`**, plus repository variable **`EMAIL_FROM`** — enable the step in YAML before using.

[`android-job-internal-release.yml`](.github/workflows/android-job-internal-release.yml) (called from [`android.yml`](.github/workflows/android.yml) for PR / manual internal-release paths) uses the **same** secrets and variable.

### Optional — Snyk

| Secret | Used by |
|--------|---------|
| `SNYK_TOKEN` | `android-job-security.yml` |

Without **`SNYK_TOKEN`**, the Snyk step is skipped (notice in the job log).

### Play Console (main CI vs internal release)

The default **Android CI** workflow uploads a **release APK** as a workflow artifact on qualifying branches. **[`internal-release.yml`](.github/workflows/internal-release.yml)** can additionally publish a signed **APK** to **Play Internal App Sharing** when **`PLAY_SERVICE_ACCOUNT_JSON`** is set and **`dry_run`** is false.

### Code scanning

Enable **Code scanning** on the repository so CodeQL results appear under **Security**.

## Local development

1. Install **Android Studio** or the **Android SDK** and set **`ANDROID_HOME`**, or rely on Gradle toolchains / SDK install via Studio.
2. Create **`local.properties`** with `sdk.dir=...` if the SDK is not in the default location.
3. From the repo root:

```bash
./gradlew assembleDebug testDebugUnitTest jacocoTestReport jacocoTestCoverageVerification ktlintCheck detekt lintDebug
```

Code health scripts (write under `Reports/`, gitignored):

```bash
python3 .github/scripts/tech_debt_scan.py
python3 .github/scripts/security_patterns_scan.py
python3 .github/scripts/codebase_health_report.py
```

(`codebase_health_report.py` expects `Reports/detekt.xml`; run `./gradlew detekt` first or copy from `app/build/reports/detekt/detekt.xml`.)

## Layout

- **App module:** [`app/`](app/)
- **Semgrep configs:** [`.semgrep/`](.semgrep/)
- **detekt config:** [`config/detekt/detekt.yml`](config/detekt/detekt.yml)
- **Scripts:** [`.github/scripts/`](.github/scripts/)
