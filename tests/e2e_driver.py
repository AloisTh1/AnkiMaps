"""Drives a real, throwaway Anki. Started by tests/e2e.sh, never installed."""

import faulthandler
import importlib
import os
import sqlite3
import sys
import time
import traceback
from pathlib import Path

from aqt import dialogs, gui_hooks, mw
from aqt.qt import (
    QApplication,
    QColor,
    QColorDialog,
    QContextMenuEvent,
    QEvent,
    QFileDialog,
    QImage,
    QInputDialog,
    QMenu,
    QMessageBox,
    QMouseEvent,
    QPoint,
    QPointF,
    Qt,
    QTimer,
    QWheelEvent,
)
from PyQt6.QtTest import QTest

OUT = Path(os.environ["AM_OUT"])
DECK = "AnkiMap dues cards"
LEFT, RIGHT, MIDDLE = Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton
CTRL, NONE = Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.NoModifier
YES = QMessageBox.StandardButton.Yes

module = importlib.import_module("AnkiMaps")
addon = module.mindmap_addon
USER_FILES = Path(module.__file__).parent / "user_files"


# --- helpers -----------------------------------------------------------------


def pause(s):
    end = time.time() + s
    yield lambda: time.time() > end


def wait(condition, what):
    end = time.time() + 15
    while not condition():
        assert time.time() < end, "timeout: " + what
        yield from pause(0.1)


def later(action):
    """Dialogs block their caller, so they are opened from outside this scenario."""
    QTimer.singleShot(0, action)


def window(kind):
    return next((w for w in QApplication.topLevelWidgets() if isinstance(w, kind) and w.isVisible()), None)


def message(text, button=None):
    yield from wait(lambda: window(QMessageBox), f"message: {text}")
    box = window(QMessageBox)
    assert text in box.text(), box.text()
    (box.button(button) if button else box.buttons()[0]).click()
    yield from pause(0.3)


def type_name(name):
    yield from wait(lambda: window(QInputDialog), "name window")
    box = window(QInputDialog)
    box.setTextValue(name)
    box.accept()
    yield from pause(0.3)


def db(sql, name="Biology"):
    connection = sqlite3.connect(USER_FILES / "mindmaps" / f"{name}.db")
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


def maps():
    return sorted(p.stem for p in (USER_FILES / "mindmaps").glob("*.db"))


def view():
    return addon._view.mindmap_view


def item(nid):
    return view()._all_view_items[nid]


def nid(front):
    return mw.col.find_notes(f'"{front}"')[0]


def key(k, modifiers=NONE, target=None, opens_dialog=False):
    target = target or addon._view
    target.activateWindow()
    yield from wait(target.isActiveWindow, "window in front")
    if opens_dialog:
        later(lambda: QTest.keyClick(target, k, modifiers))
    else:
        QTest.keyClick(target, k, modifiers)
        yield from pause(0.4)


def mouse(kind, pos, button, buttons, modifiers=NONE):
    port = view().viewport()
    pos = QPointF(pos)
    QApplication.sendEvent(port, QMouseEvent(kind, pos, port.mapToGlobal(pos), button, buttons, modifiers))


def drag(start, end, button=LEFT):
    mouse(QEvent.Type.MouseButtonPress, start, button, button)
    for step in range(1, 6):
        mouse(QEvent.Type.MouseMove, start + (end - start) * step / 5, Qt.MouseButton.NoButton, button)
        yield from pause(0.05)
    mouse(QEvent.Type.MouseButtonRelease, end, button, Qt.MouseButton.NoButton)
    yield from pause(0.3)


def click(pos, modifiers=NONE):
    mouse(QEvent.Type.MouseButtonPress, pos, LEFT, LEFT, modifiers)
    mouse(QEvent.Type.MouseButtonRelease, pos, LEFT, Qt.MouseButton.NoButton, modifiers)
    yield from pause(0.2)


def middle(nid):
    return view().mapFromScene(item(nid).sceneBoundingRect().center())


def select(*nids):
    view().scene().clearSelection()
    for i, n in enumerate(nids):
        yield from click(middle(n), CTRL if i else NONE)
    assert {i.note_id for i in view().scene().selectedItems()} == set(nids), "clicks didn't select"


def right_click(pos):
    port = view().viewport()
    event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, pos, port.mapToGlobal(pos))
    later(lambda: QApplication.sendEvent(port, event))
    yield from wait(lambda: isinstance(QApplication.activePopupWidget(), QMenu), "right-click menu")
    return QApplication.activePopupWidget()


def choose(menu, text):
    found = next(a for a in menu.actions() if a.text() == text)
    menu.setActiveAction(found)
    QTest.keyClick(menu, Qt.Key.Key_Return)
    yield from pause(0.4)


def picture(nid):
    """The note as drawn on the map."""
    rect = item(nid).sceneBoundingRect()
    area = view().mapFromScene(rect).boundingRect()
    return view().viewport().grab(area).toImage()


def open_list():
    """Tools > AnkiMaps, as the menu does it."""
    action = next(a for a in mw.form.menuTools.actions() if a.text() == "AnkiMaps")
    later(action.trigger)
    yield from wait(lambda: addon.landing_dialog and addon.landing_dialog.isVisible(), "map list")
    return addon.landing_dialog


def listed(d):
    items = [d.list_widget.item(i) for i in range(d.list_widget.count())]
    return [i.text() for i in items if i.flags() & Qt.ItemFlag.ItemIsEnabled]


def pick(d, name):
    d.list_widget.setCurrentItem(d.list_widget.findItems(name, Qt.MatchFlag.MatchExactly)[0])


def open_map(name):
    d = yield from open_list()
    pick(d, name)
    d.open_button.click()
    yield from wait(lambda: addon._view and addon._view.isVisible(), "map window")
    yield from pause(0.5)


def save_as(path):
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(path), ""))


def open_file(path):
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (str(path), ""))


def add(kind, *fields):
    note = mw.col.new_note(mw.col.models.by_name(kind))
    note.fields[: len(fields)] = fields
    mw.col.add_note(note, 1)
    return note.id


def add_to_map(search, expected):
    """A, select in the Browser, then Ctrl+M."""
    yield from key(Qt.Key.Key_A)
    browser = dialogs._dialogs["Browser"][1]
    assert browser and browser.isVisible(), "A opens the Browser"
    browser.search_for(search)
    yield from pause(0.8)
    browser.table.select_all()
    yield from pause(0.3)
    yield from key(Qt.Key.Key_M, CTRL, browser, opens_dialog=True)
    yield from message(expected)


# --- scenarios ---------------------------------------------------------------


def build():
    """Make a map: add, move, link, change how notes look, undo, search, export."""
    image = QImage(60, 40, QImage.Format.Format_RGB32)
    image.fill(QColor("red"))
    image.save(str(OUT / "heart.png"))
    mw.col.media.add_file(str(OUT / "heart.png"))
    heart = add("Basic", "heart <img src='heart.png'>", "pumps blood")
    lung = add("Basic", "lung", "takes oxygen")
    liver = add("Basic", "liver", "filters blood")
    cloze = add("Cloze", "the {{c1::kidney}} makes urine")
    add("Basic", "elsewhere", "not on the map")

    # A first map, by name, from the list.
    d = yield from open_list()
    assert listed(d) == []
    later(d.new_button.click)
    yield from type_name("Biology")
    yield from wait(lambda: addon._view and addon._view.isVisible(), "map window")

    yield from add_to_map("heart or lung", "Added 2 notes")
    assert {r[0] for r in db("select noteId from mindmap_notes")} == {heart, lung}
    # The Browser stays open between two additions.
    yield from add_to_map("liver or kidney", "Added 2 notes")
    assert {r[0] for r in db("select noteId from mindmap_notes")} == {heart, lung, liver, cloze}
    yield from add_to_map("liver", "already in the map")
    dialogs._dialogs["Browser"][1].close()
    yield from pause(0.5)

    # Spread the notes with the mouse, like a user would.
    yield from key(Qt.Key.Key_H)
    before = dict((r[0], r[1:]) for r in db("select noteId, x, y from mindmap_notes"))
    start = middle(heart)
    end = start + QPoint(-90, -60)
    expected = view().mapToScene(end) - view().mapToScene(start)
    yield from drag(start, end)
    after = dict((r[0], r[1:]) for r in db("select noteId, x, y from mindmap_notes"))
    moved = QPointF(after[heart][0] - before[heart][0], after[heart][1] - before[heart][1])
    assert (moved - expected).manhattanLength() < 5, (moved, expected)
    assert all(after[n] == before[n] for n in (lung, liver, cloze)), "only the dragged note moves"
    yield from key(Qt.Key.Key_Z, CTRL)
    assert db(f"select x, y from mindmap_notes where noteId={heart}")[0] == before[heart], "undo a move"
    yield from key(Qt.Key.Key_Y, CTRL)
    assert db(f"select x, y from mindmap_notes where noteId={heart}")[0] == after[heart], "redo a move"
    yield from select(lung, liver)
    yield from drag(middle(lung), middle(lung) + QPoint(30, 25))
    both = dict((r[0], r[1:]) for r in db("select noteId, x, y from mindmap_notes"))
    assert both[lung] != after[lung] and both[liver] != after[liver] and both[cloze] == after[cloze]

    # The arrow follows the order of the clicks, in each of the six styles.
    w = addon._view
    link = "select fromNoteId, toNoteId, connectionType from connections"
    yield from key(Qt.Key.Key_H)
    yield from select(lung, heart)
    w.type_selector.button_group.button(3).click()
    yield from key(Qt.Key.Key_C)
    assert db(link) == [(lung, heart, 3)], db(link)
    for style in range(6):
        w.type_selector.button_group.button(style).click()
        yield from pause(0.1)
        assert db(link) == [(lung, heart, style)], db(link)
    w.size_selector.setValue(6)
    QColorDialog.getColor = staticmethod(lambda *a, **k: QColor("#ff0000"))
    w.color_button.click()
    yield from pause(0.2)
    assert db("select size, color from connections") == [(6, "#ff0000")]
    yield from key(Qt.Key.Key_Z, CTRL)
    assert db("select color from connections")[0][0].lower() == "#cacaca", "undo a color"
    yield from key(Qt.Key.Key_Y, CTRL)
    yield from key(Qt.Key.Key_C)
    assert db(link) == [], "C again removes the link"
    yield from key(Qt.Key.Key_Z, CTRL)
    assert db(link) == [(lung, heart, 5)] and len(view()._all_lines) == 1, "undo brings the link back"

    # Right-click a link: label, then delete.
    def on_link():
        line = view()._all_lines
        line = next(iter(line.values() if isinstance(line, dict) else line))
        return view().mapFromScene(line.mapToScene(line.line().pointAt(0.3)))

    menu = yield from right_click(on_link())
    later(lambda: QTest.keyClick(menu, Qt.Key.Key_Return))
    menu.setActiveAction(menu.actions()[0])
    yield from type_name("oxygen")
    assert db("select label from connections") == [("oxygen",)]
    menu = yield from right_click(on_link())
    yield from choose(menu, "Remove Label")
    assert db("select label from connections") == [("",)]
    menu = yield from right_click(on_link())
    yield from choose(menu, "Delete Connection")
    assert db(link) == []
    yield from key(Qt.Key.Key_Z, CTRL)
    assert len(db(link)) == 1

    # Fields shown, by right-click and with F.
    before = picture(lung)
    menu = yield from right_click(middle(lung))
    front, back = (a.defaultWidget() for a in menu.actions())
    assert (front.text(), back.text()) == ("Front", "Back") and front.isChecked() and not back.isChecked()
    back.click()
    yield from pause(0.3)
    menu.close()
    assert db(f"select fieldsToShow from mindmap_notes where noteId={lung}") == [("0,1",)]
    view().scene().clearSelection()
    yield from pause(0.2)
    assert picture(lung) != before, "the back is drawn"
    yield from select(lung, liver)
    yield from key(Qt.Key.Key_F, opens_dialog=True)
    yield from wait(lambda: isinstance(QApplication.activePopupWidget(), QMenu), "F opens the fields")
    menu = QApplication.activePopupWidget()
    back = menu.actions()[1].defaultWidget()
    assert not back.isChecked(), "Back is shown on one of the two notes only"
    back.click()
    menu.close()
    yield from pause(0.2)
    assert db(f"select fieldsToShow from mindmap_notes where noteId={liver}") == [("0,1",)]

    # Resize by the corner, and change the text size.
    corner = item(liver).sceneBoundingRect().bottomRight() - QPointF(6, 6)
    grip = view().mapFromScene(corner)
    x, y = db(f"select x, y from mindmap_notes where noteId={liver}")[0]
    yield from drag(grip, grip + QPoint(40, 0))
    assert db(f"select width from mindmap_notes where noteId={liver}")[0][0] > 215
    assert db(f"select x, y from mindmap_notes where noteId={liver}")[0] == (x, y), (
        "resizing must not move the note"
    )
    yield from select(heart)
    w.font_size_selector.setValue(20)
    assert db("select noteId from mindmap_notes where fontSize=20") == [(heart,)]

    # Hide cloze answers, then show them again.
    view().scene().clearSelection()
    yield from pause(0.2)
    shown = picture(cloze)
    yield from key(Qt.Key.Key_B)
    assert picture(cloze) != shown, "B hides the cloze answer"
    yield from key(Qt.Key.Key_B)
    assert picture(cloze) == shown

    # E and double-click open the note in the Browser; an edit reaches the map.
    for how in ("E", "double-click"):
        if how == "E":
            yield from select(lung)
            yield from key(Qt.Key.Key_E)
        else:
            mouse(QEvent.Type.MouseButtonDblClick, middle(lung), LEFT, LEFT)
            mouse(QEvent.Type.MouseButtonRelease, middle(lung), LEFT, Qt.MouseButton.NoButton)
        yield from pause(1)
        browser = dialogs._dialogs["Browser"][1]
        assert browser and list(browser.table.get_selected_note_ids() or [lung]) == [lung], how
        assert browser.table.len() == 1 and str(lung) in browser.current_search(), how
        if how == "E":
            browser.close()
            yield from pause(0.5)
    browser.table.select_all()
    yield from wait(lambda: browser.editor.note, "note in the editor")
    note = browser.editor.note
    note["Front"] = "lung edited"
    mw.col.update_note(note)
    gui_hooks.editor_did_fire_typing_timer(note)
    yield from pause(0.3)
    assert "lung edited" in item(lung).document.toPlainText(), item(lung).document.toPlainText()
    browser.close()
    yield from pause(0.5)

    # Search looks in every field, shown or not.
    w.search_bar.setText("PUMPS")
    yield from pause(0.8)
    assert view()._search_highlighted_ids == {heart}, view()._search_highlighted_ids
    centre = view().mapToScene(view().viewport().rect().center())
    assert item(heart).sceneBoundingRect().contains(centre), "the result is centred"
    w.search_bar.setText("")
    yield from pause(0.8)
    assert not view()._search_highlighted_ids

    # Remove from the map, not from Anki.
    yield from select(lung)
    for answer, left in ((QMessageBox.StandardButton.No, 4), (YES, 3)):
        yield from key(Qt.Key.Key_D, opens_dialog=True)
        yield from message("Remove 1 note(s)", answer)
        assert len(db("select 1 from mindmap_notes")) == left
    assert db(link) == [] and mw.col.find_notes(f"nid:{lung}"), "the note stays in Anki"
    yield from key(Qt.Key.Key_Z, CTRL)
    assert len(db("select 1 from mindmap_notes")) == 4 and len(db(link)) == 1, (
        "undo brings note and link back"
    )

    # Export a picture and a PDF.
    view().scene().clearSelection()
    for name in ("map.png", "map.jpg", "map.pdf"):
        save_as(OUT / name)
        yield from key(Qt.Key.Key_X, opens_dialog=True)
        yield from message("Mindmap exported")
        if name != "map.pdf":
            image = QImage(str(OUT / name))
            colors = {
                image.pixelColor(x, y).name()
                for x in range(0, image.width(), 9)
                for y in range(0, image.height(), 9)
            }
            assert len(colors) > 5, f"{name} is blank: {colors}"
    assert (OUT / "map.pdf").read_bytes().startswith(b"%PDF") and (OUT / "map.pdf").stat().st_size > 2000

    # Zoom, pan, fit, centre, minimap.
    port = view().viewport()

    def scale():
        return view().transform().m11()

    def centre():
        return view().mapToScene(port.rect().center())

    old = scale()
    for turn in (120, -120):
        spot = QPointF(port.rect().center())
        QApplication.sendEvent(
            port,
            QWheelEvent(
                spot,
                port.mapToGlobal(spot),
                QPoint(),
                QPoint(0, turn),
                Qt.MouseButton.NoButton,
                CTRL,
                Qt.ScrollPhase.NoScrollPhase,
                False,
            ),
        )
        yield from pause(0.2)
        assert (scale() > old * 1.1) if turn > 0 else abs(scale() - old) < 0.01, (old, scale())
    old = centre()
    yield from drag(QPoint(200, 200), QPoint(120, 150), MIDDLE)
    assert (centre() - old).manhattanLength() > 50, "the middle button moves the view"
    yield from select(cloze)
    yield from key(Qt.Key.Key_Z)
    assert item(cloze).sceneBoundingRect().contains(centre()), "Z centres the selection"
    yield from key(Qt.Key.Key_H)
    seen = view().mapToScene(port.rect()).boundingRect()
    assert all(seen.contains(i.sceneBoundingRect()) for i in view()._all_view_items.values()), (
        "H fits the map"
    )
    for _ in range(8):
        w.zoom_in()
    old = centre()
    QTest.mouseClick(w.minimap, LEFT, NONE, QPoint(12, 12))
    yield from pause(0.3)
    first = centre()
    QTest.mouseClick(w.minimap, LEFT, NONE, QPoint(w.minimap.width() - 12, w.minimap.height() - 12))
    yield from pause(0.3)
    assert first != old and centre().x() > first.x() and centre().y() > first.y(), (
        "the minimap moves the view"
    )
    w.minimap_button.click()
    assert not w.minimap.isVisible()
    w.minimap_button.click()

    # A note deleted in Anki leaves the map.
    extra = add("Basic", "temporary", "x")
    yield from add_to_map("temporary", "Added 1 notes")
    dialogs._dialogs["Browser"][1].close()
    mw.col.remove_notes([extra])
    yield from wait(lambda: extra not in view()._all_view_items, "deleted note leaves the map")
    assert not db(f"select 1 from mindmap_notes where noteId={extra}")

    # Close and reopen: everything is where it was.
    saved = db("select * from mindmap_notes order by noteId"), db("select * from connections")
    w.close()
    yield from pause(0.5)
    yield from open_map("Biology")
    assert len(view()._all_view_items) == 4 and len(view()._all_lines) == 1
    assert saved == (db("select * from mindmap_notes order by noteId"), db("select * from connections"))
    # A second map: its notes come from the same Browser, and must not land in the first one.
    yield from key(Qt.Key.Key_A)
    yield from key(Qt.Key.Key_O, opens_dialog=True)
    yield from wait(lambda: addon.landing_dialog and addon.landing_dialog.isVisible(), "O opens the list")
    later(addon.landing_dialog.new_button.click)
    yield from type_name("Second")
    yield from wait(lambda: addon._view and addon._view.isVisible(), "second map")
    yield from add_to_map("elsewhere", "Added 1 notes")
    assert (
        len(db("select 1 from mindmap_notes", "Second")) == 1 and len(db("select 1 from mindmap_notes")) == 4
    )


def make_review(card_id, due):
    card = mw.col.get_card(card_id)
    card.type = card.queue = 2
    card.ivl, card.factor, card.due = 10, 2500, mw.col.sched.today + due
    mw.col.update_card(card)


def review():
    """S reviews the new and due cards of the map, and nothing else."""
    heart, lung, liver, cloze = nid("heart"), nid("lung"), nid("liver"), nid("kidney")
    card = {n: mw.col.card_ids_of_note(n)[0] for n in (heart, lung, liver, cloze)}
    make_review(card[heart], 0)
    make_review(card[lung], 5)
    mw.col.sched.suspend_cards([card[liver]])
    yield from open_map("Biology")
    w = addon._view

    yield from key(Qt.Key.Key_S)
    yield from wait(lambda: mw.state == "review" and mw.reviewer.card, "review starts")
    deck = mw.col.decks.id_for_name(DECK)
    assert set(mw.col.find_cards(f'deck:"{DECK}"')) == {card[heart], card[cloze]}, "only the map's due cards"
    assert "(2)" in w.reviews_button.text(), w.reviews_button.text()
    print("tooltip:", repr(w.reviews_button.toolTip()))
    assert "2 of 2 left" in w.reviews_button.toolTip(), w.reviews_button.toolTip()

    def current():
        return mw.reviewer.card.nid

    def blurred():
        return {n for n, i in view()._all_view_items.items() if i._blur_effect.isEnabled()}

    first = current()
    others = {heart, lung, liver, cloze} - {first}
    assert blurred() == others and item(first)._mask_item.isVisible(), (
        "the current note is masked, the rest blurred"
    )
    w.activateWindow()
    yield from pause(0.5)
    QTest.keyPress(w, Qt.Key.Key_P)
    yield from pause(0.2)
    assert not blurred() & view()._currently_visible_ids and item(first)._mask_item.isVisible(), (
        "P shows the others only"
    )
    QTest.keyRelease(w, Qt.Key.Key_P)
    yield from pause(0.2)
    assert blurred() == others
    mw.reviewer._showAnswer()
    yield from pause(1.2)
    assert not item(first)._mask_item.isVisible(), "the answer uncovers the note"

    # An answer counts as a normal review.
    count = mw.col.db.scalar("select count() from revlog")
    mw.reviewer._answerCard(4)
    yield from wait(lambda: mw.reviewer.card and current() != first, "next card")
    assert mw.col.db.scalar("select count() from revlog") == count + 1
    assert mw.col.get_card(card[first]).ivl > 0 and mw.col.get_card(card[first]).did == 1, "back in its deck"
    assert "1 of 2 left" in w.reviews_button.toolTip(), w.reviews_button.toolTip()
    assert blurred() == {heart, lung, liver, cloze} - {current()}

    # S again stops, from the map and from Anki's own window.
    for target, name in ((w, "map"), (mw, "Anki's window")):
        if mw.state != "review":
            yield from key(Qt.Key.Key_S)
            yield from wait(lambda: mw.state == "review", "review restarts")
        yield from key(Qt.Key.Key_S, target=target)
        yield from pause(0.5)
        assert mw.state != "review", f"S doesn't stop the review from the {name}"
        assert not mw.col.decks.id_for_name(DECK) and not blurred(), f"stopped from the {name}"
        assert all(mw.col.get_card(c).did == 1 for c in card.values())

    # The last card ends the review by itself.
    yield from key(Qt.Key.Key_S)
    yield from wait(lambda: mw.state == "review" and mw.reviewer.card, "last card")
    mw.reviewer._showAnswer()
    yield from pause(0.5)
    mw.reviewer._answerCard(4)
    yield from wait(lambda: mw.state != "review", "review ends")
    yield from pause(0.5)
    assert not mw.col.decks.id_for_name(DECK) and not blurred()
    yield from key(Qt.Key.Key_S, opens_dialog=True)
    yield from message("No matching due cards")  # only the suspended card is left
    assert not mw.col.decks.id_for_name(DECK)

    # Once the map is closed, S is Anki's again.
    w.close()
    yield from pause(0.5)
    mw.moveToState("deckBrowser")
    yield from key(Qt.Key.Key_S, target=mw)
    assert mw.state == "overview", mw.state


def library():
    """The map list: sort, search, rename, delete, share, back up, update."""
    d = yield from open_list()
    assert maps() == ["Biology", "Second"]
    pick(d, "Biology")
    assert "Nodes: 4" in d.info_label.text() and "Connections: 1" in d.info_label.text(), d.info_label.text()
    d.search_input.setText("sec")
    assert listed(d) == ["Second"], listed(d)
    d.search_input.setText("")

    pick(d, "Second")
    later(d.rename_button.click)
    yield from type_name("Biology")
    yield from message("already exists")
    later(d.rename_button.click)
    yield from type_name("Renamed")
    assert maps() == ["Biology", "Renamed"] and len(db("select 1 from mindmap_notes", "Renamed")) == 1

    # Export one, export all, import under a free name.
    pick(d, "Biology")
    save_as(OUT / "copy")
    later(d.export_selected_button.click)
    yield from message("Exported 'Biology'")
    QFileDialog.getExistingDirectory = staticmethod(lambda *a, **k: str(OUT / "all"))
    later(d.export_all_button.click)
    yield from message("Exported 2 mindmap file(s)")
    assert sorted(p.name for p in (OUT / "all").iterdir()) == ["Biology.db", "Renamed.db"]
    open_file(OUT / "copy.db")
    later(d.import_button.click)
    yield from message("Imported mindmap 'copy'")
    open_file(OUT / "all" / "Biology.db")
    later(d.import_button.click)
    yield from message("already existed")
    assert len(maps()) == 4
    everything = "select * from mindmap_notes order by noteId"
    assert all(db(everything, n) == db(everything) for n in maps() if n != "Renamed")

    # A bundle carries the map, its notes and their media.
    pick(d, "Biology")
    save_as(OUT / "share")
    later(d.export_bundle_button.click)
    yield from message("Nodes: 4/4 exported")

    for name in [n for n in maps() if n != "Biology"]:
        pick(d, name)
        later(d.delete_button.click)
        yield from message("permanently delete", YES)
    assert maps() == listed(d) == ["Biology"]

    # The theme is kept, and reaches the map.
    assert d.theme_selector.currentText() == "Light"
    d.theme_selector.setCurrentText("Dark")
    d.reject()
    yield from pause(0.5)
    yield from open_map("Biology")
    assert addon._view._theme_mode == "Dark" and mw.addonManager.getConfig("AnkiMaps")["theme_mode"] == "Dark"

    # Each opening and closing makes a backup; the five most recent stay.
    backups = USER_FILES / "backups"
    for _ in range(4):
        yield from pause(1.1)
        addon._view.close()
        yield from pause(1.1)
        yield from open_map("Biology")
    kept = sorted(p for p in backups.rglob("backup_*.db") if "Biology" in str(p))
    assert len(kept) == 5, kept
    connection = sqlite3.connect(kept[-1])
    assert len(connection.execute("select * from mindmap_notes").fetchall()) == 4, "a backup holds the map"
    connection.close()
    addon._view.close()
    yield from pause(0.5)

    # Updating the add-on keeps the maps and the backups.
    before = db(everything)
    result = mw.addonManager.install(os.environ["AM_PACKAGE"])
    assert not hasattr(result, "errmsg"), result
    assert maps() == ["Biology"] and db(everything) == before
    assert len(list(backups.rglob("backup_*.db"))) >= 5
    assert mw.addonManager.getConfig("AnkiMaps")["theme_mode"] == "Dark"


def crash():
    """Anki dies in the middle of a review."""
    mw.col.sched.unsuspend_cards(mw.col.find_cards("liver"))
    yield from open_map("Biology")
    yield from key(Qt.Key.Key_S)
    yield from wait(lambda: mw.state == "review" and mw.reviewer.card, "review starts")
    assert mw.col.find_cards(f'deck:"{DECK}"')


def recover():
    """The next start puts the cards back and the map still opens."""
    yield from pause(0.5)
    assert not mw.col.decks.id_for_name(DECK), "temporary deck left behind"
    assert mw.col.db.scalar("select count() from cards where did != 1 or odid != 0") == 0
    yield from open_map("Biology")
    assert len(view()._all_view_items) == 4 and len(view()._all_lines) == 1


def receive():
    """Someone else, without these notes, opens the shared map."""
    assert mw.col.note_count() == 0
    # Both profiles share the add-on folder: the sender's map is removed first.
    d = yield from open_list()
    pick(d, "Biology")
    later(d.delete_button.click)
    yield from message("permanently delete", YES)
    open_file(OUT / "share.ankimapsbundle")
    later(d.import_bundle_button.click)
    yield from message("Nodes: 4/4 imported")
    name = maps()[0]
    assert mw.col.note_count() == 4 and mw.col.media.have("heart.png")
    d.reject()
    yield from pause(0.5)
    yield from open_map(name)
    assert len(view()._all_view_items) == 4 and len(view()._all_lines) == 1
    texts = " ".join(i.document.toPlainText() for i in view()._all_view_items.values())
    assert "lung" in texts and "liver" in texts, texts
    addon._view.grab().save(str(OUT / "received.png"))


def run():
    faulthandler.dump_traceback_later(110, exit=True, file=sys.__stderr__)  # a hang shows where it stopped
    part = os.environ["AM_PART"]
    gen, ready, busy = globals()[part](), [None], []

    def step():
        if busy:
            return
        busy.append(1)
        try:
            if ready[0] is None or ready[0]():
                ready[0] = next(gen)
        except StopIteration:
            print(f"E2E OK: {part}")
            os._exit(0)
        except BaseException:
            traceback.print_exc()
            (addon._view or mw).grab().save(str(OUT / "failure.png"))
            os._exit(1)
        finally:
            busy.clear()

    mw._am_timer = t = QTimer(mw)
    t.timeout.connect(step)
    t.start(30)


gui_hooks.profile_did_open.append(lambda: QTimer.singleShot(2000, run))
