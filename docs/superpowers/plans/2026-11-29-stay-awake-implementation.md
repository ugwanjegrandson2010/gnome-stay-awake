# Stay Awake Module Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a GNOME Shell 51 cup-indicator extension that reliably toggles a blocking sleep inhibitor and survives restarts.

**Architecture:** An ESM GNOME Shell extension owns a Gio.Subprocess running `systemd-inhibit`; a GSettings boolean is the single source of truth and also drives a CLI toggle. Contract tests validate static artifacts; an integration test toggles the setting and observes the real inhibitor list.

**Tech Stack:** GJS / GNOME Shell 51 ESM, GSettings, systemd-inhibit, Python stdlib unittest, bash.

**Spec:** docs/superpowers/specs/2026-11-29-stay-awake-design.md

## Global Constraints
- UUID: `stay-awake@hermes.local`
- Shell version: `51`
- Schema: `org.gnome.shell.extensions.stay-awake`, key `enabled`, default `true`
- Inhibitor argv contains `--what=sleep:idle:handle-lid-switch` and `--mode=block`
- No third-party Python dependencies

## Review Focus
- Shell restart while enabled: inhibitor must be recreated — integration test after `gnome-extensions enable`.
- User disables while subprocess dying: no orphan process — contract + integration test.
- Schema not compiled: `getSettings()` must find local schema — compile check in contract test.
- Double-click/race: toggle must be idempotent — integration toggle twice.
- Uninstall: installer `uninstall` must leave no orphan process — installer test.

---

### Task 1: Contract tests for extension artifacts (RED first)

**Files:**
- Create: `tests/test_contract.py`
- Test: `tests/test_contract.py`

- [ ] **Step 1: Write failing tests asserting metadata, schema, icon, CLI, install script and extension.js contract contents**
- [ ] **Step 2: Run `python3 -m unittest discover -s tests -v`; expect FAIL because artifacts do not exist**
- [ ] **Step 3: Commit the failing test skeleton**

### Task 2: Schema, metadata and extension skeleton

**Files:**
- Create: `stay-awake@hermes.local/metadata.json`
- Create: `stay-awake@hermes.local/schemas/org.gnome.shell.extensions.stay-awake.gschema.xml`
- Generate: `stay-awake@hermes.local/schemas/gschemas.compiled`
- Create: `stay-awake@hermes.local/extension.js`
- Create: `stay-awake@hermes.local/stylesheet.css`

**Interfaces:**
- Produces: extension UUID and schema consumed by tasks 3 and 4.

- [ ] **Step 1: Create metadata.json with uuid, name, shell-version 51, settings-schema**
- [ ] **Step 2: Create schema XML and compile with `glib-compile-schemas schemas/`**
- [ ] **Step 3: Implement minimal extension.js: panel cup button, click toggles `enabled`, no inhibitor yet**
- [ ] **Step 4: Run contract tests; expect artifact checks for inhibitor argv to still fail**
- [ ] **Step 5: Commit**

### Task 3: Inhibitor lifecycle and watchdog

**Files:**
- Modify: `stay-awake@hermes.local/extension.js`
- Test: `tests/test_integration.py`

- [ ] **Step 1: Write integration test that toggles `enabled` via CLI and checks `systemd-inhibit --list` for `stay-awake`**
- [ ] **Step 2: Run integration test; expect FAIL (no inhibitor)**
- [ ] **Step 3: Implement `_start`, `_stop`, `_ensureInhibitor`, `changed::enabled` sync and 20s watchdog in extension.js**
- [ ] **Step 4: Install extension, enable it, run integration test; expect PASS**
- [ ] **Step 5: Commit**

### Task 4: CLI, installer, docs, repo

**Files:**
- Create: `bin/stay-awake-toggle`
- Create: `scripts/install.sh`
- Create: `README.md`, `LICENSE`, `CHANGELOG.md`
- Create: `.gitignore`

- [ ] **Step 1: Write CLI that reads/sets schema via `gsettings --schemadir`**
- [ ] **Step 2: Write installer with `install|uninstall|status` commands and orphan cleanup**
- [ ] **Step 3: Write README with install, usage, uninstall, test commands**
- [ ] **Step 4: Run full test suite; expect PASS**
- [ ] **Step 5: Commit**

### Revision: Task 3 now implemented in daemon

The inhibitor was moved from `extension.js` to `bin/stay-awake-daemon.py` and
`systemd/stay-awake.service` because the running Wayland shell cannot rescan
new extensions. Contract and integration tests were updated first (RED), then
the daemon implemented (GREEN). The extension is UI-only.

### Review fixes (2026-11-29)
- Panel icon now follows `changed::enabled`, verified by a Node behavior test.
- Daemon watchdog with kill-group cleanup, verified by a live crash test.
- Live tests stop the installed service during the run to avoid two daemons
  sharing one GSettings key.
- Accepted review notes: extra CLI verbs and `status` commands are intentional
  conveniences; schema path duplication is kept for shell/Python/JS simplicity.

### Task 5: Publish and bug sweep

- [ ] **Step 1: `gh repo create ugwanjegrandson2010/gnome-stay-awake --public --source=. --push`**
- [ ] **Step 2: Verify remote commit via `git ls-remote` and `gh api`**
- [ ] **Step 3: Run bug-sweep checklist; add regression tests for every failure found**
- [ ] **Step 4: Disable old `hermes-stay-awake.service` only after live extension verified**
- [ ] **Step 5: Final full verification and report**
