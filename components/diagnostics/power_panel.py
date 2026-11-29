"""Inert Power menu for the nested Waybar preview."""

import sys

from dropdown import Dropdown, Gdk, Gtk, GtkLayerShell

ACTIONS = ("Lock", "Log out", "Restart", "Shut down")
PREVIEW_NOTICE = "Preview only. No session actions are run."


class PowerMenu(Dropdown):
    def __init__(self):
        # The 100 px tab starts after the left group’s 6 px margin and 1 px border.
        super().__init__("power-menu", "Power menu", 57,
                         edge=GtkLayerShell.Edge.LEFT, minimum_margin=7)
        self.tab_text = "⏻ Power menu"
        self.selected = None

    def build_content(self):
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        content.set_size_request(270, -1)
        content.get_style_context().add_class("power-panel")

        self.pages = Gtk.Stack()
        content.add(self.pages)
        menu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.pages.add_named(menu, "menu")
        self.actions = {}
        for action in ACTIONS:
            button = Gtk.Button(label=action)
            button.connect("clicked", self.request, action)
            menu.add(button)
            self.actions[action] = button

        confirmation = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.pages.add_named(confirmation, "confirmation")
        self.question = Gtk.Label(xalign=0)
        self.question.get_style_context().add_class("power-question")
        confirmation.add(self.question)
        controls = Gtk.Box(spacing=6, homogeneous=True)
        self.cancel_button = Gtk.Button(label="Cancel")
        self.cancel_button.connect("clicked", self.cancel)
        self.confirm_button = Gtk.Button()
        self.confirm_button.connect("clicked", self.confirm)
        controls.add(self.cancel_button)
        controls.add(self.confirm_button)
        confirmation.add(controls)

        self.notice = Gtk.Label(label=PREVIEW_NOTICE, xalign=0, wrap=True, max_width_chars=34)
        content.add(self.notice)
        return content

    def show_menu(self, focus="Lock"):
        self.selected = None
        self.pages.set_visible_child_name("menu")
        self.actions[focus].grab_focus()

    def on_open(self):
        self.notice.set_text(PREVIEW_NOTICE)
        self.show_menu()

    def request(self, _button, action):
        self.notice.set_text(PREVIEW_NOTICE)
        if action == "Lock":
            self.finish(action)
            return
        self.selected = action
        self.question.set_text(f"{action}?")
        self.confirm_button.set_label(action)
        self.pages.set_visible_child_name("confirmation")
        self.cancel_button.grab_focus()

    def cancel(self, *_):
        if self.selected is not None:
            self.show_menu(self.selected)

    def confirm(self, *_):
        if self.selected is not None:
            self.finish(self.selected)

    def finish(self, action):
        self.notice.set_text(f"Preview only: {action} was not run.")
        self.show_menu(action)

    def key_press(self, window, event):
        if event.keyval == Gdk.KEY_Escape and self.selected is not None:
            self.cancel()
            return True
        return super().key_press(window, event)


if __name__ == "__main__":
    raise SystemExit(PowerMenu().run(sys.argv))
