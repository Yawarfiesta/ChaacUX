"""Draw independent parallax layers on a Wayland background surface."""

from dataclasses import dataclass
import os
import signal
import subprocess as sp

import three_realms

PAN_DURATION_US = 360_000


@dataclass
class Pan:
    start: float = 0.0
    target: int = 0
    started_at: int = 0

    def position(self, now: int) -> float:
        progress = max(0.0, min(1.0, (now - self.started_at) / PAN_DURATION_US))
        eased = progress * progress * (3 - 2 * progress)
        return self.start + (self.target - self.start) * eased

    def moving(self, now: int) -> bool:
        return self.position(now) != self.target

    def step(self, direction: int, now: int, *, animate: bool = True) -> bool:
        target = max(-1, min(1, self.target + direction))
        if target == self.target:
            return False
        self.start = self.position(now) if animate else target
        self.target = target
        self.started_at = now
        return True


def scene_viewport(size, canvas, output, framing):
    width, height = size
    if framing == "fit":
        fit = min(canvas[0] / width, canvas[1] / height)
        scale = fit * max(output[0] / canvas[0], output[1] / canvas[1])
    else:
        scale = max(output[0] / width, output[1] / height)
    return (output[0] - width * scale) / 2, (output[1] - height * scale) / 2, scale


def draw_scene(context, size, shift, layers, position, viewport):
    width, height = size
    x, y, scale = viewport
    overscan = 1 + 2 * shift / width
    margin_y = height * (overscan - 1) / 2
    context.save()
    context.translate(x, y)
    context.scale(scale, scale)
    context.rectangle(0, 0, width, height)
    context.clip()
    for surface, depth, opacity in layers:
        context.save()
        context.translate(position * shift * depth - shift, -margin_y)
        context.scale(overscan, overscan)
        context.set_source_surface(surface)
        context.paint_with_alpha(opacity)
        context.restore()
    context.restore()


def run(config, folders, control, active_workspace, *, live_geometry=None, animate=True):
    import cairo
    import gi

    gi.require_version("Gdk", "3.0")
    gi.require_version("GdkPixbuf", "2.0")
    gi.require_version("Gtk", "3.0")
    gi.require_version("GtkLayerShell", "0.1")
    gi.require_foreign("cairo")
    from gi.repository import Gdk, GdkPixbuf, GLib, GLibUnix, Gtk, GtkLayerShell

    from bake import load_scene

    if not GtkLayerShell.is_supported():
        raise RuntimeError("Animated landscapes need Wayland layer shell")

    monitor = None
    if live_geometry is not None:
        display = Gdk.Display.get_default()
        matches = []
        for index in range(display.get_n_monitors()):
            candidate = display.get_monitor(index)
            bounds = candidate.get_geometry()
            if (bounds.x, bounds.y, bounds.width, bounds.height) == live_geometry:
                matches.append(candidate)
        if len(matches) != 1:
            raise RuntimeError(f"Could not uniquely match the Wayland monitor at {live_geometry}")
        monitor = matches[0]

    scenes = {}
    for workspace, folder in folders.items():
        size, shift, images = load_scene(folder, layer_count=3)
        width, height = size
        layers = []
        for image, depth, opacity in images:
            pixbuf = GdkPixbuf.Pixbuf.new_from_bytes(
                GLib.Bytes.new(image.tobytes()), GdkPixbuf.Colorspace.RGB,
                True, 8, width, height, width * 4,
            )
            surface = Gdk.cairo_surface_create_from_pixbuf(pixbuf, 1, None)
            layers.append((surface, depth, opacity))
        scenes[workspace] = size, shift, layers
    pans = {workspace: Pan() for workspace in scenes}
    background = Gdk.RGBA()
    background.parse(config.canvas_color)

    window = Gtk.Window()
    GtkLayerShell.init_for_window(window)
    if monitor is None:
        GtkLayerShell.set_namespace(window, "chaacux-landscape-preview")
        GtkLayerShell.set_layer(window, GtkLayerShell.Layer.BACKGROUND)
    else:
        GtkLayerShell.set_namespace(window, "chaacux-landscape")
        GtkLayerShell.set_monitor(window, monitor)
        GtkLayerShell.set_layer(window, GtkLayerShell.Layer.BOTTOM)
    edge_type = GtkLayerShell.Edge
    for edge in (edge_type.TOP, edge_type.RIGHT, edge_type.BOTTOM, edge_type.LEFT):
        GtkLayerShell.set_anchor(window, edge, True)
    GtkLayerShell.set_exclusive_zone(window, -1)
    window.connect("realize", lambda widget: widget.get_window().input_shape_combine_region(cairo.Region(), 0, 0))
    drawing = Gtk.DrawingArea()
    window.add(drawing)

    workspace = active_workspace()
    tick_id = None

    def draw(widget, context):
        Gdk.cairo_set_source_rgba(context, background)
        context.paint()
        if workspace in scenes:
            size, shift, layers = scenes[workspace]
            output = widget.get_allocated_width(), widget.get_allocated_height()
            viewport = scene_viewport(size, config.canvas_size, output, config.framing)
            draw_scene(context, size, shift, layers, pans[workspace].position(GLib.get_monotonic_time()), viewport)
        return False

    def tick(widget, _clock):
        nonlocal tick_id
        widget.queue_draw()
        if workspace in pans and pans[workspace].moving(GLib.get_monotonic_time()):
            return True
        tick_id = None
        return False

    def redraw():
        nonlocal tick_id
        if monitor is not None and workspace not in pans:
            if tick_id is not None:
                drawing.remove_tick_callback(tick_id)
                tick_id = None
            window.hide()
            return
        if not window.get_visible():
            window.show_all()
        drawing.queue_draw()
        if tick_id is None and workspace in pans and pans[workspace].moving(GLib.get_monotonic_time()):
            tick_id = drawing.add_tick_callback(tick)

    def pan_ready(*_):
        command = control.recv(32)
        if command in (b"left", b"right") and workspace in pans:
            direction = -1 if command == b"left" else 1
            if pans[workspace].step(direction, GLib.get_monotonic_time(), animate=animate):
                redraw()
        return True

    def quit_preview(*_):
        Gtk.main_quit()
        return True

    pending = b""

    def events_ready(fd, *_):
        nonlocal pending, workspace
        data = os.read(fd, 65536)
        if not data:
            return quit_preview()
        lines = (pending + data).split(b"\n")
        pending = lines.pop()
        if any(three_realms.is_workspace_event(line) for line in lines):
            try:
                workspace = active_workspace()
            except sp.CalledProcessError:
                return quit_preview()
            redraw()
        return True

    events = sp.Popen(["niri", "msg", "--json", "event-stream"], stdout=sp.PIPE)
    try:
        assert events.stdout is not None
        priority = GLib.PRIORITY_DEFAULT
        sources = [
            GLibUnix.fd_add_full(priority, events.stdout.fileno(), GLib.IO_IN | GLib.IO_HUP, events_ready),
            GLibUnix.fd_add_full(priority, control.fileno(), GLib.IO_IN, pan_ready),
            GLibUnix.signal_add(priority, signal.SIGTERM, quit_preview),
            GLibUnix.signal_add(priority, signal.SIGINT, quit_preview),
        ]
        try:
            drawing.connect("draw", draw)
            redraw()
            Gtk.main()
        finally:
            for source in sources:
                GLib.source_remove(source)
            window.destroy()
    finally:
        three_realms.stop_process(events)
        events.stdout.close()
    return 0
