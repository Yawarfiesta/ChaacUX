#!/usr/bin/env python3
"""Drive the staged QML greeter with Qt mouse and keyboard events."""

import argparse
from contextlib import contextmanager
from pathlib import Path
import tempfile

from PySide6.QtCore import QObject, QPointF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage
from PySide6.QtTest import QTest

from preview import load_view
from stage import DEFAULT_PACK, REALMS, stage

K = Qt.Key
MOD = Qt.KeyboardModifier
PALETTES = (
    ("#162A39", "#EAC978"),
    ("#142821", "#7BC4A5"),
    ("#231E30", "#DF8F64"),
)


@contextmanager
def opened(theme, size, warnings):
    view = load_view(theme, *size)
    view.engine().warnings.connect(lambda errors: warnings.extend(error.toString() for error in errors))
    assert view.rootObject(), view.errors()
    view.show()
    try:
        assert QTest.qWaitForWindowExposed(view, 4000), "Preview window did not open"
        QTest.qWait(160)
        assert (view.width(), view.height()) == size, (view.width(), view.height())
        yield view
    finally:
        view.close()
        view.deleteLater()
        QTest.qWait(50)


def find(view, name):
    item = view.rootObject().findChild(QObject, name)
    if item is not None:
        return item
    # Repeater delegates can be visual children without being QObject children.
    items = [view.rootObject()]
    while items:
        item = items.pop()
        if item.objectName() == name:
            return item
        items.extend(item.childItems())
    raise AssertionError(name)


def focused(view, name):
    assert view.activeFocusItem().objectName() == name, view.activeFocusItem().objectName()


def key(view, code, modifier=MOD.NoModifier):
    QTest.keyClick(view, code, modifier)
    QTest.qWait(35)


def mouse(view, name):
    item = find(view, name)
    point = item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
    QTest.mouseClick(view, Qt.MouseButton.LeftButton, MOD.NoModifier, point)
    QTest.qWait(60)


def expect_realm(view, index):
    root = view.rootObject()
    assert root.property("realmIndex") == index
    panel, accent = PALETTES[index]
    assert root.property("surface") == QColor(panel)
    assert root.property("accent") == QColor(accent)
    assert find(view, "panel").property("color").alpha() == 255
    assert [find(view, name).property("selected") for name in REALMS] == [
        number == index for number in range(len(REALMS))
    ]


def artwork_matches(view, theme, index):
    screen = view.grabWindow()
    assert not screen.isNull()
    assert abs(screen.width() / screen.height() - 16 / 9) < 0.005
    art = QImage(str(theme / "artwork" / REALMS[index] / "composite.png"))
    assert not art.isNull()
    # Compare averaged samples near both edges and the center against the original PNG.
    # These are below the seam, outside the sign-in panel, and above the footer gradient.
    for x_fraction in (0.017, 0.50, 0.978):
        x, y = round(screen.width() * x_fraction), round(screen.height() * 0.716)
        src_x = round(art.width() * x / screen.width())
        src_y = round(art.height() * (y - (screen.height() - screen.width() / 3)) / (screen.width() / 3))
        def mean(image, x, y, radius):
            colors = [image.pixelColor(x + dx, y + dy).getRgb()[:3]
                      for dx in range(-radius, radius + 1) for dy in range(-radius, radius + 1)]
            return [sum(channel) / len(colors) for channel in zip(*colors)]
        actual, source = mean(screen, x, y, 3), mean(art, src_x, src_y, 6)
        assert max(abs(a - b) for a, b in zip(actual, source)) < 28, (REALMS[index], x_fraction, actual, source)
    return screen


def test_interactions(view, theme, screenshots):
    focused(view, "password")
    account = find(view, "account")
    password = find(view, "password")
    session = find(view, "session")
    expect_realm(view, 0)
    key(view, K.Key_Backtab)
    focused(view, "account")
    key(view, K.Key_A, MOD.ControlModifier)
    for letter in (K.Key_S, K.Key_K, K.Key_Y):
        key(view, letter)
    key(view, K.Key_Return)
    focused(view, "password")
    for letter in (K.Key_M, K.Key_O, K.Key_C, K.Key_K):
        key(view, letter)
    assert password.property("displayText") != password.property("text")
    frame = view.grabWindow()
    scale = frame.width() / view.width()
    edge = password.mapToScene(QPointF(password.width() / 2, 1))
    assert frame.pixelColor(round(edge.x() * scale), round(edge.y() * scale)) == QColor("#E5DDC9")
    key(view, K.Key_Tab)
    focused(view, "submit")
    key(view, K.Key_Tab)
    focused(view, "session")
    key(view, K.Key_Space)
    assert find(view, "sessionPopup").property("visible"), "Session picker did not open by keyboard"
    QTest.qWait(120)
    key(view, K.Key_Down)
    assert session.property("highlightedIndex") == 1
    key(view, K.Key_Return)
    assert session.property("currentIndex") == 1, session.property("currentIndex")
    key(view, K.Key_Tab)
    focused(view, "celestial")
    key(view, K.Key_Right)
    focused(view, "terrestrial")
    expect_realm(view, 1)
    mouse(view, "xibalba")
    expect_realm(view, 2)
    mouse(view, "xibalba")
    expect_realm(view, 2)
    assert account.property("text") == "sky"
    assert password.property("text") == "mock"
    assert session.property("currentText") == "GNOME"

    for index, realm in enumerate(REALMS):
        mouse(view, realm)
        expect_realm(view, index)
        screen = artwork_matches(view, theme, index)
        if screenshots:
            assert screen.save(str(screenshots / f"{realm}.png"))
    assert (account.property("text"), password.property("text"), session.property("currentIndex")) == ("sky", "mock", 1)
    mouse(view, "submit")
    QTest.qWait(300)
    assert view.rootObject().property("notice") == "Sign-in accepted."
    assert not password.property("text")
    mouse(view, "submit")
    QTest.qWait(300)
    assert view.rootObject().property("notice") == "Sign-in failed. Try again."
    focused(view, "password")

    mouse(view, "power")
    assert find(view, "powerMenu").property("visible")
    key(view, K.Key_Down)
    key(view, K.Key_Return)
    assert find(view, "confirmation").property("visible")
    focused(view, "cancelPower")
    key(view, K.Key_Escape)
    assert not find(view, "confirmation").property("visible")
    focused(view, "power")
    assert "simulated restart" not in view.title()
    mouse(view, "power")
    key(view, K.Key_Down)
    key(view, K.Key_Return)
    key(view, K.Key_Tab)
    focused(view, "confirmPower")
    key(view, K.Key_Return)
    assert "simulated restart" in view.title()
    print("1024×576: all palettes, full-width artwork, form persistence, keyboard session picker, and simulated actions passed")


def test_compact(view, screenshots):
    root = view.rootObject()
    body, panel, footer = (find(view, key) for key in ("body", "panel", "footer"))
    identity = find(view, "identity")
    if root.property("stacked"):
        assert panel.y() >= identity.y() + identity.height()
    else:
        assert panel.x() >= identity.x() + identity.width()
    power, xibalba = find(view, "power"), find(view, "xibalba")
    assert xibalba.mapToScene(QPointF()).x() + xibalba.width() < power.mapToScene(QPointF()).x()
    assert body.height() < footer.y()

    # Tab through the clipped body: focus must scroll the session picker fully into view.
    focused(view, "password")
    key(view, K.Key_Tab)
    key(view, K.Key_Tab)
    focused(view, "session")
    session = find(view, "session")
    y = session.mapToScene(QPointF()).y()
    assert 0 <= y and y + session.height() <= body.height(), (y, session.height(), body.height())
    key(view, K.Key_Space)
    assert find(view, "sessionPopup").property("visible")
    key(view, K.Key_Escape)
    key(view, K.Key_Tab)
    focused(view, "celestial")
    key(view, K.Key_Left)
    expect_realm(view, 2)
    if screenshots:
        assert view.grabWindow().save(str(screenshots / f"compact-{view.width()}x{view.height()}.png"))
    print(f"{view.width()}×{view.height()}: compact focus order, scrolling, popup, and footer fit passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, default=DEFAULT_PACK)
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    app = QGuiApplication(["chaacux-greeter-test"])
    warnings = []
    with tempfile.TemporaryDirectory(prefix="chaacux-sddm-test-") as scratch:
        theme = Path(scratch) / "theme"
        stage(args.pack, theme)
        with opened(theme, (1024, 576), warnings) as view:
            test_interactions(view, theme, args.screenshots)
        for size in ((640, 360), (360, 600), (280, 245)):
            with opened(theme, size, warnings) as view:
                test_compact(view, args.screenshots)
        override = theme / "theme.conf.user"
        for name, expected in (("teRRestrial", 1), ("Xibalba", 2), ("invalid", 0)):
            override.write_text(f"[General]\nRealm={name}\n", encoding="utf-8")
            with opened(theme, (640, 360), warnings) as view:
                expect_realm(view, expected)
        print("theme.conf.user: both overrides and the invalid-name fallback passed")
    assert not warnings, "\n".join(warnings)
    app.quit()


if __name__ == "__main__":
    main()
