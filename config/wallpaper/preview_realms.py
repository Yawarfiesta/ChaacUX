#!/usr/bin/env python3
"""Preview ChaacUX Three Realms in an isolated nested Niri and Parra session."""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
import signal
import subprocess as sp
import sys
import tempfile

from PIL import Image

HERE = Path(__file__).resolve().parent
SCENE_RENDERER = HERE.parent.parent / "components" / "realm-preview"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
sys.path.insert(1, str(SCENE_RENDERER))

import three_realms  # noqa: E402
from bake import bake, load_scene  # noqa: E402

OUTPUT = "winit"
PREVIEW_KDL = HERE / "preview-realms.kdl"
REDUCED_MOTION_TOML = HERE / "parra-reduced-motion.toml"


def resolve_parra_config(reduced_motion: bool = True) -> Path | None:
    if reduced_motion:
        return REDUCED_MOTION_TOML
    user_config = three_realms.expand_path(
        os.environ.get("XDG_CONFIG_HOME", "~/.config")
    ) / "parra" / "niri.toml"
    return user_config if user_config.is_file() else None


def niri_outputs() -> dict:
    return json.loads(sp.check_output(["niri", "msg", "--json", "outputs"], timeout=5))


def prepare_preview_images(
    config: three_realms.RealmsConfig, scene: Path | None, private: Path
) -> dict[int, Path]:
    if scene is None:
        return three_realms.prepare_workspace_images(config)
    if config.workspace_realms.get(2) != "terrestrial":
        raise ValueError("--terrestrial-scene requires workspace 2 to map to terrestrial")

    size, shift, layers = load_scene(scene, layer_count=3)
    source = private / "terrestrial-center.png"
    bake(size, shift, layers, position=0).save(source)
    workspaces = {idx: realm for idx, realm in config.workspace_realms.items() if idx != 2}
    sources = {realm: config.realm_sources[realm] for realm in workspaces.values()}
    images = three_realms.prepare_workspace_images(
        replace(config, workspace_realms=workspaces, realm_sources=sources)
    )
    images[2] = three_realms.prepare_image(
        "terrestrial-center", source, config.framing, config.canvas_size,
        config.canvas_color, config.cache_dir,
    )
    return images


def run_nested_worker(args: argparse.Namespace) -> int:
    if (
        not os.environ.get("WAYLAND_DISPLAY")
        or not os.environ.get("NIRI_SOCKET")
        or os.environ["WAYLAND_DISPLAY"] == args.host_display
        or os.environ["NIRI_SOCKET"] == args.host_socket
        or set(niri_outputs()) != {OUTPUT}
    ):
        raise RuntimeError("Three Realms preview requires a private nested Niri output")

    def interrupt(*_):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)

    parra = three_realms.find_parra()
    parra_cfg = resolve_parra_config(reduced_motion=not args.live_motion)

    with tempfile.TemporaryDirectory(
        prefix="cx-realms-", dir=os.environ["XDG_RUNTIME_DIR"]
    ) as tmp:
        private = Path(tmp)
        config = three_realms.load_config(
            config_path=args.config,
            pack_override=args.pack,
            framing_override=args.framing,
            cache_dir_override=private / "prepared",
        )
        try:
            workspace_images = prepare_preview_images(config, args.terrestrial_scene, private)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"preview_realms.py: {error}", file=sys.stderr)
            return 1

        fallback = private / "fallback.png"
        Image.new("RGB", (64, 64), config.canvas_color).save(fallback, format="PNG")

        flags = three_realms.parra_flags(
            parra_config=parra_cfg,
            parra_socket=private / "p.sock",
            parra_state=private / "state.toml",
            parra_cache_dir=private / "cache",
        )
        daemon = None
        try:
            daemon = three_realms.ensure_parra_daemon(parra, flags)
            sp.run(
                [parra, "set", "--output", OUTPUT, *flags, str(fallback)],
                check=True,
                timeout=8,
            )
            three_realms.watch(
                parra,
                workspace_images,
                flags=flags,
                outputs_filter={OUTPUT},
            )
        except SystemExit:
            return 0
        finally:
            three_realms.stop_process(daemon)
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_cfg = three_realms.expand_path(
        os.environ.get("CHAACUX_REALMS_CONFIG", three_realms.DEFAULT_CONFIG)
    )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=default_cfg, help="TOML configuration file")
    parser.add_argument("--pack", type=Path, default=None, help="Override artwork pack directory")
    parser.add_argument(
        "--terrestrial-scene", type=Path, metavar="DIR",
        help="Render workspace 2 from a three-layer scene.toml in DIR",
    )
    parser.add_argument(
        "--framing",
        choices=three_realms.VALID_FRAMINGS,
        default=None,
        help="Override framing mode (fit or native)",
    )
    motion = parser.add_mutually_exclusive_group()
    motion.add_argument(
        "--reduced-motion",
        action="store_true",
        help="Use parra-reduced-motion.toml (default; disables Parra scroll and zoom)",
    )
    motion.add_argument(
        "--live-motion",
        action="store_true",
        help="Use ~/.config/parra/niri.toml instead of parra-reduced-motion.toml",
    )
    parser.add_argument("--nested-worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--host-display", default="", help=argparse.SUPPRESS)
    parser.add_argument("--host-socket", default="", help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.nested_worker:
        return run_nested_worker(args)

    # Validate config, artwork paths, Niri KDL, and Parra config before launching nested Niri.
    three_realms.load_config(
        config_path=args.config,
        pack_override=args.pack,
        framing_override=args.framing,
    )

    env = os.environ.copy()
    if not (env.get("WAYLAND_DISPLAY") or env.get("DISPLAY")):
        raise SystemExit("preview_realms.py: run from a graphical session")

    host_display = env.get("WAYLAND_DISPLAY", "")
    host_socket = env.pop("NIRI_SOCKET", "")
    env.pop("NIRI_CONFIG", None)

    sp.run(["niri", "validate", "-c", str(PREVIEW_KDL)], check=True, env=env)
    parra_cfg = resolve_parra_config(reduced_motion=not args.live_motion)
    if parra_cfg is not None:
        sp.run(
            [three_realms.find_parra(), "daemon", "--backend", "niri", "--config", str(parra_cfg), "--check"],
            check=True,
            env=env,
        )

    worker_cmd = [
        sys.executable,
        "-B",
        str(Path(__file__).resolve()),
        "--nested-worker",
        "--host-display",
        host_display,
        "--host-socket",
        host_socket,
        "--config",
        str(args.config.resolve()),
    ]
    if args.pack is not None:
        worker_cmd.extend(["--pack", str(args.pack.resolve())])
    if args.terrestrial_scene is not None:
        worker_cmd.extend(["--terrestrial-scene", str(args.terrestrial_scene.resolve())])
    if args.framing is not None:
        worker_cmd.extend(["--framing", args.framing])
    if args.live_motion:
        worker_cmd.append("--live-motion")

    os.execvpe(
        "dbus-run-session",
        ["dbus-run-session", "--", "niri", "-c", str(PREVIEW_KDL), "--", *worker_cmd],
        env,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
