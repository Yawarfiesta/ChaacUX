# ChaacUX roadmap

ChaacUX owns the desktop components, themes, and preview and integration
instructions. The sibling Chaac Assist workspace tracks workstation diagnosis,
the observed setup, and recovery. Each development project owns its own
toolchain and checks. A checked-in configuration is not proof that it is active.

## Where we are

| Area | Status |
| --- | --- |
| Terminal | The [Xibalba theme and isolated Ghostty preview](README.md#xibalba-v01-for-ghostty) and [Niri shortcut](config/niri/terminal.kdl) are checked in. Chaac Assist records a config check and a preview smoke test, not a normal work trial. |
| Bar | [Waybar v0.1](config/waybar/README.md) includes the Tzolk’in indicator, glyph assets, and GTK inset. Live acceptance is in progress. |
| Wallpaper | The [Earth watcher](config/wallpaper/earth-realm.md) follows Niri workspace index 2 and temporarily overrides Parra per output. It does not assign wallpaper to the other realms. The [Three Realms browser preview and still-image baker](components/realm-preview/README.md) are prototypes, not live integrations. |

On 24 November 2026, Chaac Assist recorded one ChaacUX Waybar running at the
top of the Niri session, with the stock bar stopped. The active Niri config
and its rollback copy passed syntax checks. A fresh login and rollback were
not tested in that observation. The repository’s Niri candidate is not the
active user config.

## Next: accept Waybar and Tzolk’in

Use the current **top** bar and confirm what's running before testing. The
older `docs/plans/waybar-tzolkin-preview.md` describes a bottom-bar preview
alongside the stock bar; don't start a second bar to recreate that setup.

- [ ] Switch workspaces and focus a window with a long title. Check that the
  focused workspace, status controls, calendar name, and glyph stay legible.
- [x] Hover for the tooltip and open the calendar inset. Check that its date
  and sign match the bar. Click again to focus the same inset; dismiss it with
  **Escape** and confirm the bar remains usable.
- [x] Run `python3 -B -m unittest discover -s components/tzolkin -v` from the
  checkout root. Review the candidate configuration, runtime dependencies,
  glyph assets and credits together. Keep the unresolved Imix provenance
  question visible in the decision.
- [ ] With separate approval, verify that a fresh Niri login starts exactly
  one intended bar. Verify rollback separately: back up the effective Niri
  config, validate the known-good rollback config before applying it, and
  confirm the stock bar returns and the session is usable. Preserve the GNOME
  fallback.

**Live result:** The user confirmed that hover, click, visual legibility,
and Escape worked. The live check also confirmed that the inset matched the
bar date and that a second launch focused the same inset. The specific
workspace-switch and long-title scenario was not reported separately.
Fresh login and rollback remain untested.

**Checkout result:** Nine calendar tests passed. The Waybar JSON and Niri
candidate validated, the popup's GTK dependencies loaded, and all 20 glyph
asset sets and original SVG checksums were verified. Imix font provenance
remains unresolved.

Record **pass**, **fail**, or **not tested** for each check. Fix observed
failures before accepting the candidate. Record what can ship separately from
any decision to change live startup settings.

## In parallel: finish the workstation rehearsal

In Chaac Assist, use Xibalba for a normal work session and judge diffs, failed
checks, selection, and keyboard focus. Record **keep**, **revise**, or **drop**.
Separately, restore one already-backed-up, non-sensitive file to a scratch
location and verify its contents. If no backup exists, record that gap rather
than substituting a Git checkout.

## After acceptance

1. **Diagnostics dropdown:** Press the **Diagnostics** control in the top
   bar to open a contrasting dropdown beneath it. While open, the control
   takes on the dropdown’s shade so it reads as a folder tab attached to the
   panel. Press it again or use **Escape** to close.
   - Show current CPU usage, GPU usage, and RAM usage, each with a graph
     covering the last 20 minutes on a shared time axis.
   - Use one lightweight sampler while the preview is running. Show partial
     history as it fills in and mark missing readings as gaps, not zeroes.
   - This replaces the earlier one-hour CPU/RAM/temperature concept in
     `docs/ideas.md`.
2. **Power menu:** Put a solid copper button with a dark power icon at the
   far left of Waybar, before the workspaces. Give it an accessible
   **Power menu** label. Opening it shows **Lock**, **Log out**,
   **Restart**, and **Shut down** without performing an action.
   - Confirm Log out, Restart, and Shut down individually. Escape or
     **Cancel** must dismiss the confirmation without doing anything.
   - Preview the menu with inert actions before connecting it to the
     session. Keep the existing idle inhibitor separate.
3. **Three Realms:** Confirm the Earth override and restore behavior first.
   Then assess artwork availability and reuse terms, confirm reduced-motion
   behavior, and agree on how the other realms should interact with Parra
   before attempting a live integration.
   - Treat Wacah Chan as an optional realm theme pack, not a workstation
     installer. Preview named palettes and Waybar styles from explicit paths
     before considering workspace-driven switching. Keep Ghostty and the
     current Waybar configuration as the baseline; launcher and notification
     themes apply only to tools the user already runs.
   - Keep Niri layout changes separate from wallpaper switching. Validate
     candidate configs outside the live config tree and require explicit
     approval, a backup, and a rollback path before activation.
