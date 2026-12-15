"""Council session planner. All briefs stay inside the local window."""
from gi.repository import Gtk

SEATS = {
    "ChatGPT": "", "Claude": "", "Antigravity": "",
    "DeepSeek R1": "Local · Ollama", "Gemini": "API free tier",
    "DeepSeek": "Metered API", "Grok": "Metered API",
    "OpenCode": "CLI", "Factory Droid": "CLI",
}
ROUNDS = {
    "Cooperation": ["Independent proposals", "Peer review", "Shared answer"],
    "Team competition": ["Team proposals", "Cross-team critique", "Final answers and your decision"],
    "Death match": ["Opening answers", "Rebuttals", "Your decision"],
}


def choice(values, active):
    box = Gtk.ComboBoxText()
    for value in values:
        box.append_text(value)
    box.set_active(active)
    return box


class Council(Gtk.Window):
    def __init__(self):
        super().__init__(title="The Council")
        self.set_default_size(540, 620)
        self.set_name("council")
        scroll = Gtk.ScrolledWindow()
        self.add(scroll)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=18)
        scroll.add(self.body)
        self.mode = choice(ROUNDS, 0)
        self.body.pack_start(Gtk.Label(label="The Council  ·  Local session planner", xalign=0), False, False, 0)
        self.body.pack_start(self.mode, False, False, 0)
        self.rows = Gtk.Grid(column_spacing=15, row_spacing=4)
        self.body.pack_start(self.rows, False, False, 0)
        self.selections = {}
        for i, (name, access) in enumerate(SEATS.items()):
            self.rows.attach(Gtk.Label(label=name, xalign=0), 0, i, 1, 1)
            self.rows.attach(Gtk.Label(label=access, xalign=0), 1, i, 1, 1)
            controls = Gtk.Stack()
            for mode in ROUNDS:
                if mode == "Team competition":
                    widget = choice(["Sitting out", "Team A", "Team B"], [1, 2, 2][i] if i < 3 else 0)
                else:
                    widget = Gtk.CheckButton(label="Include")
                    widget.set_active(i < (2 if mode == "Death match" else 3))
                widget.get_accessible().set_name(name + " · " + mode)
                controls.add_named(widget, mode)
            self.selections[name] = controls
            self.rows.attach(controls, 2, i, 1, 1)
        self.body.pack_start(Gtk.Label(label="Shared brief", xalign=0), False, False, 0)
        self.brief = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR)
        self.brief.set_size_request(-1, 72)
        self.brief.get_accessible().set_name("Shared brief")
        self.body.pack_start(self.brief, False, False, 0)
        preview = Gtk.Button(label="Preview session")
        self.body.pack_start(preview, False, False, 0)
        self.result = Gtk.Label(xalign=0, selectable=True, wrap=True)
        self.body.pack_start(self.result, False, False, 0)
        preview.connect("clicked", self.preview)
        self.mode.connect("changed", self.change_format)
        self.brief.get_buffer().connect("changed", lambda *_: self.result.set_text(""))
        for stack in self.selections.values():
            for widget in stack.get_children():
                widget.connect("changed" if isinstance(widget, Gtk.ComboBoxText) else "toggled",
                               lambda *_: self.result.set_text(""))
        self.show_all()
        self.change_format()

    def change_format(self, *_):
        for stack in self.selections.values():
            stack.set_visible_child_name(self.mode.get_active_text())
        self.result.set_text("")

    def preview(self, *_):
        buf = self.brief.get_buffer()
        brief = buf.get_text(*buf.get_bounds(), True).strip()
        mode = self.mode.get_active_text()
        seats = {name: stack.get_visible_child() for name, stack in self.selections.items()}
        if not brief:
            self.result.set_text("Enter a shared brief.")
            self.brief.grab_focus()
            return
        if mode == "Team competition":
            teams = {team: [n for n, w in seats.items() if w.get_active_text() == team]
                     for team in ("Team A", "Team B")}
            if not all(teams.values()):
                self.result.set_text("Assign at least one participant to each team.")
                return
            lineup = "\n".join(f"{team} · {', '.join(names)}" for team, names in teams.items())
        else:
            names = [n for n, w in seats.items() if w.get_active()]
            if len(names) < 2 or (mode == "Death match" and len(names) != 2):
                self.result.set_text("Choose exactly two duelists." if mode == "Death match" else "Choose at least two participants.")
                return
            lineup = (" vs. " if mode == "Death match" else " · ").join(names)
        self.result.set_text(f"{mode}\n{lineup}\n\n{brief}\n\n" + " → ".join(ROUNDS[mode]))
