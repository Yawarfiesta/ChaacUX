#!/usr/bin/env python3
"""Preview ChaacUX Three Realms in an isolated nested Niri and Parra session."""

from __future__ import annotations

import argparse
from collections.abc import Iterator
from contextlib import ExitStack, suppress
from dataclasses import replace
from functools import partial
import json
import os
from pathlib import Path
import selectors
import signal
import socket
import subprocess as sp
import sys
import tempfile
from typing import BinaryIO

from PIL import Image

HERE = Path(__file__).resolve().parent
SCENE_RENDERER = HERE.parent.parent / "components" / "realm-preview"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
sys.path.insert(1, str(SCENE_RENDERER))

import three_realms  # noqa: E402
from bake import POSITIONS, bake, load_scene  # noqa: E402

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
) -> tuple[dict[int, Path], tuple[Path, ...]]:
    if scene is None:
        return three_realms.prepare_workspace_images(config), ()
    if config.workspace_realms.get(2) != "terrestrial":
        raise ValueError("--terrestrial-scene requires workspace 2 to map to terrestrial")

    size, shift, layers = load_scene(scene, layer_count=3)
    workspaces = {idx: realm for idx, realm in config.workspace_realms.items() if idx != 2}
    sources = {realm: config.realm_sources[realm] for realm in workspaces.values()}
    images = three_realms.prepare_workspace_images(
        replace(config, workspace_realms=workspaces, realm_sources=sources)
    )
    frames = []
    for name, position in POSITIONS:
        frame_name = f"terrestrial-{name}"
        source = private / f"{frame_name}.png"
        bake(size, shift, layers, position).save(source)
        frames.append(three_realms.prepare_image(
            frame_name, source, config.framing, config.canvas_size,
            config.canvas_color, config.cache_dir,
        ))
    images[2] = frames[1]
    return images, tuple(frames)


def horizontal_updates(
    events: BinaryIO, control: socket.socket, images: dict[int, Path], frames: tuple[Path, ...]
) -> Iterator[None]:
    position = 1
    pending = b""
    with selectors.DefaultSelector() as selector:
        selector.register(events, selectors.EVENT_READ)
        selector.register(control, selectors.EVENT_READ)
        while True:
            for key, _ in selector.select():
                if key.fileobj is control:
                    command = control.recv(32)
                    if command not in (b"left", b"right"):
                        continue
                    step = -1 if command == b"left" else 1
                    next_position = max(0, min(len(frames) - 1, position + step))
                    if next_position != position:
                        position = next_position
                        images[2] = frames[position]
                        yield
                    continue

                # Read the pipe directly so select can see every complete line.
                data = os.read(events.fileno(), 65536)
                if not data:
                    return
                lines = (pending + data).split(b"\n")
                pending = lines.pop()
                for line in lines:
                    if three_realms.is_workspace_event(line):
                        yield


def pan_socket_path(niri_socket: str) -> Path:
    return Path(niri_socket).with_suffix(".chaacux-pan")


def send_pan(direction: str) -> int:
    niri_socket = os.environ.get("NIRI_SOCKET")
    if niri_socket:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as sender:
            with suppress(FileNotFoundError, ConnectionRefusedError):
                sender.sendto(direction.encode("ascii"), str(pan_socket_path(niri_socket)))
    return 0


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
    ) as tmp, ExitStack() as stack:
        private = Path(tmp)
        config = three_realms.load_config(
            config_path=args.config,
            pack_override=args.pack,
            framing_override=args.framing,
            cache_dir_override=private / "prepared",
        )
        try:
            workspace_images, frames = prepare_preview_images(config, args.terrestrial_scene, private)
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
            updates = three_realms.workspace_updates
            if frames:
                control = stack.enter_context(socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM))
                control_path = pan_socket_path(os.environ["NIRI_SOCKET"])
                control.bind(str(control_path))
                stack.callback(control_path.unlink, missing_ok=True)
                updates = partial(horizontal_updates, control=control, images=workspace_images, frames=frames)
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
                updates=updates,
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
    parser.add_argument("--pan", choices=("left", "right"), help=argparse.SUPPRESS)
    parser.add_argument("--host-display", default="", help=argparse.SUPPRESS)
    parser.add_argument("--host-socket", default="", help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.pan:
        return send_pan(args.pan)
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
    env["CHAACUX_PREVIEW_PYTHON"] = sys.executable
    env["CHAACUX_PREVIEW_SCRIPT"] = str(Path(__file__).resolve())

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
