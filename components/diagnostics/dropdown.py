"""Shared Waybar tab state and layer-shell placement for preview dropdowns."""

import json
from pathlib import Path
import signal
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, Gio, GLib, Gtk, GtkLayerShell

SIGNAL_PATH = "/org/chaacux/DropdownPreview"
SIGNAL_INTERFACE = "org.chaacux.DropdownPreview"
# Status-group right inset (6 + 1), trailing slots (40 + 112 + 54),
# and half of the 100 px Diagnostics tab. See waybar.css.
DIAGNOSTICS_CENTER_FROM_RIGHT = 263


class Dropdown(Gtk.Application):
    def __init__(self, slug, title, center_from_right):
        super().__init__(application_id=f"org.chaacux.{title}Preview",
                         flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.slug = slug
        self.title = title
        self.center_from_right = center_from_right
        self.panel = None
        self.pipe_watch = 0
        self.signal_watch = 0
        self.bus_watch = 0

    def do_command_line(self, command_line):
        args = command_line.get_arguments()[1:]
        remote = command_line.get_is_remote()
        if args == ["--serve"] and not remote:
            if not GtkLayerShell.is_supported():
                command_line.printerr_literal(f"{self.title} needs a layer-shell compositor.\n")
                return 1
            self.hold()
            self.pipe_watch = GLib.io_add_watch(
                sys.stdout.fileno(), GLib.PRIORITY_DEFAULT, GLib.IO_ERR | GLib.IO_HUP,
                self.pipe_closed,
            )
            self.signal_watch = GLib.unix_signal_add(
                GLib.PRIORITY_DEFAULT, signal.SIGTERM, self.stop,
            )
            self.bus_watch = self.get_dbus_connection().signal_subscribe(
                None, SIGNAL_INTERFACE, "Opening", SIGNAL_PATH, None,
                Gio.DBusSignalFlags.NONE, self.peer_opening,
            )
            self.publish(False)
            self.start()
            return 0
        if args == ["--toggle"] and remote:
            self.toggle()
            return 0
        return 2

    def start(self):
        pass

    def do_shutdown(self):
        if self.bus_watch:
            self.get_dbus_connection().signal_unsubscribe(self.bus_watch)
        for source in (self.pipe_watch, self.signal_watch):
            if source:
                GLib.source_remove(source)
        Gtk.Application.do_shutdown(self)

    def pipe_closed(self, *_):
        self.pipe_watch = 0
        self.quit()
        return GLib.SOURCE_REMOVE

    def stop(self):
        self.signal_watch = 0
        self.quit()
        return GLib.SOURCE_REMOVE

    def publish(self, opened):
        try:
            print(json.dumps({"text": self.title, "class": "open" if opened else "closed"}),
                  flush=True)
        except BrokenPipeError:
            self.quit()

    def peer_opening(self, _bus, _sender, _path, _interface, _signal, params):
        if params.unpack() != (self.slug,) and self.panel and self.panel.get_visible():
            self.close_panel()

    def toggle(self):
        if self.panel is None:
            self.panel = self.create_panel()
        if self.panel.get_visible():
            self.close_panel()
        else:
            self.get_dbus_connection().emit_signal(
                None, SIGNAL_PATH, SIGNAL_INTERFACE, "Opening", GLib.Variant("(s)", (self.slug,)),
            )
            self.panel.show_all()
            self.panel.present()
            self.on_open()
            self.publish(True)

    def on_open(self):
        pass

    def on_close(self):
        pass

    def close_panel(self, *_):
        self.on_close()
        self.panel.hide()
        self.publish(False)
        return True

    def key_press(self, _window, event):
        return self.close_panel() if event.keyval == Gdk.KEY_Escape else False

    def create_panel(self):
        window = Gtk.ApplicationWindow(application=self, title=self.title)
        window.set_name("preview-dropdown")
        window.set_decorated(False)
        window.set_resizable(False)
        GtkLayerShell.init_for_window(window)
        GtkLayerShell.set_namespace(window, f"chaacux-{self.slug}-panel")
        GtkLayerShell.set_layer(window, GtkLayerShell.Layer.OVERLAY)
        GtkLayerShell.set_anchor(window, GtkLayerShell.Edge.TOP, True)
        GtkLayerShell.set_anchor(window, GtkLayerShell.Edge.RIGHT, True)
        # Zone zero starts below Waybar's reserved space.
        GtkLayerShell.set_exclusive_zone(window, 0)
        # Only the isolated preview takes keyboard focus while the panel is open.
        GtkLayerShell.set_keyboard_mode(window, GtkLayerShell.KeyboardMode.EXCLUSIVE)
        window.connect("key-press-event", self.key_press)
        window.connect("delete-event", self.close_panel)

        css = Gtk.CssProvider()
        css.load_from_path(str(Path(__file__).with_name("panel.css")))
        Gtk.StyleContext.add_provider_for_screen(
            window.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        content = self.build_content()
        content.set_name("dropdown-content")
        window.add(content)
        content.show_all()
        width = content.get_preferred_width()[1]
        GtkLayerShell.set_margin(window, GtkLayerShell.Edge.RIGHT,
                                 max(0, self.center_from_right - width // 2))
        return window
