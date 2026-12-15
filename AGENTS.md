
# ChaacUX — Agent Instructions

## Mission
Build a modular, visually distinctive Wayland desktop environment
inspired by Maya manuscripts, architecture, materials and cosmology.

ChaacUX is NOT a Linux distribution.
Fedora is the current reference system; portability is desirable.

## Environment
- Fedora 45
- Hyprland (Lua-configured, scrolling layout) Wayland compositor
- NVIDIA RTX 2070
- Ghostty terminal
- Zsh shell
- Waybar
- GNOME retained as a working fallback

Verify installed versions and configuration before assuming details.

## Design language
- Hyprland's scrolling columns evoke successive manuscript folios.
- Obsidian and limestone form the structural surfaces.
- Jade, copper and ochre provide restrained accents.
- Legibility, keyboard navigation and responsiveness are essential.
- Maya imagery should be historically informed.
- Never present invented glyphs as authentic historical writing.
- Elaborate imagery belongs primarily in backgrounds and artwork.
- Controls and icons should remain simple and readable.

## Engineering rules
1. Inspect before modifying.
2. Implement only the explicitly requested milestone.
3. Prefer existing working tools over introducing dependencies.
4. Keep components modular and version-controlled.
5. Never overwrite working dotfiles without a backup and approval.
6. Do not change the kernel, drivers, bootloader or system services
   unless explicitly authorized.
7. Avoid unattended privileged commands and destructive operations.
8. Never use sudo unless approval is explicitly given.
9. Provide a rollback path for changes to live configurations.
10. Test configuration syntax before activating changes.
11. Preserve the working GNOME session.
12. Explain what changed and how it was verified.

## Scope control
- Do not redesign unrelated components.
- Do not propose a distro migration.
- Do not introduce a custom framework without demonstrated need.
- Put optional ideas in docs/ideas.md; do not implement them.
- Stop when the requested acceptance criteria are satisfied.

## Completion report
For each task report:
- Files changed
- Tests or checks performed
- Remaining issues
- Rollback instructions, when relevant
- One suggested next step
