import os

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Nemo", "3.0")
from gi.repository import Gio
from gi.repository import GLib
from gi.repository import GObject
from gi.repository import Gtk
from gi.repository import Nemo

# cspell:words cpio tzst zipx zpaq newfolder zipi openasarchive PEAUTILS

# Match compound and split archives by their final suffix, regardless of case.
ARCHIVE_SUFFIXES = (
    ".001",
    ".7z",
    ".ace",
    ".alz",
    ".apk",
    ".ar",
    ".arc",
    ".arj",
    ".br",
    ".bz",
    ".bz2",
    ".cab",
    ".cpio",
    ".deb",
    ".dmg",
    ".ear",
    ".gz",
    ".iso",
    ".jar",
    ".lha",
    ".lzh",
    ".lz",
    ".lz4",
    ".lzma",
    ".lzo",
    ".pea",
    ".r00",
    ".rar",
    ".rpm",
    ".tar",
    ".tbz",
    ".tbz2",
    ".tgz",
    ".txz",
    ".tzst",
    ".war",
    ".wim",
    ".xar",
    ".xz",
    ".z",
    ".z01",
    ".zip",
    ".zipx",
    ".zpaq",
    ".zst",
)

ARCHIVE_ACTIONS = (
    ("extract", "展開先を指定…", "-ext2main"),
    ("extract-here", "ここに展開", "-ext2here"),
    ("extract-smart", "ここに展開（必要な場合だけ新規フォルダー）", "-ext2folder"),
    ("extract-new-folder", "ここに展開（常に新規フォルダー）", "-ext2newfolder"),
    ("test", "アーカイブの整合性をチェック", "-ext2test"),
    ("convert", "アーカイブの形式を変換…", "-add2convert"),
)

COMPRESSION_ACTIONS = (
    ("compress", "圧縮…", "-add2archive"),
    ("compress-7z", "7z に圧縮", "-add27zi"),
    ("compress-zip", "ZIP に圧縮", "-add2zipi"),
)


class PeaZipMenuProvider(GObject.GObject, Nemo.MenuProvider):
    def get_file_items(self, window, files):
        peazip = GLib.find_program_in_path("peazip")
        if not peazip or not files or any(file.get_uri_scheme() != "file" for file in files):
            return ()

        paths = [file.get_location().get_path() for file in files]
        if not all(paths):
            return ()

        actions = []
        if all(
            not file.is_directory() and file.get_name().casefold().endswith(ARCHIVE_SUFFIXES)
            for file in files
        ):
            actions.extend(ARCHIVE_ACTIONS)

        single_file = len(files) == 1 and not files[0].is_directory()
        if single_file:
            actions.append(("open", "アーカイブとして開く", "-ext2openasarchive"))

        actions.extend(COMPRESSION_ACTIONS)
        if single_file:
            actions.append(("split", "ファイルを分割…", "-add2split"))

        submenu = Nemo.Menu()
        for name, label, option in actions:
            submenu.append_item(self.menu_item(window, name, label, [peazip, option, *paths]))

        if len(files) == 1:
            folder = os.path.dirname(paths[0]) if single_file else paths[0]
            submenu.append_item(
                self.menu_item(
                    window,
                    "browse",
                    "PeaZip で場所を開く",
                    [peazip, "-ext2open", folder],
                )
            )

        # The Pea file tools executable is installed alongside PeaZip.
        pea = os.path.join(os.path.dirname(os.path.realpath(peazip)), "pea")
        if os.path.isfile(pea) and os.access(pea, os.X_OK):
            submenu.append_item(
                self.menu_item(
                    window,
                    "tools",
                    "CRC・ハッシュ・ファイルツール…",
                    [pea, "PEAUTILS", "12", *paths],
                )
            )

        item = Nemo.MenuItem(name="PeaZip::menu", label="PeaZip", icon="peazip")
        item.set_submenu(submenu)
        return (item,)

    def get_background_items(self, window, folder):
        peazip = GLib.find_program_in_path("peazip")
        if not peazip or folder.get_uri_scheme() != "file":
            return ()

        path = folder.get_location().get_path()
        if not path:
            return ()

        return (
            self.menu_item(
                window,
                "browse-current",
                "PeaZip でこのフォルダーを開く",
                [peazip, "-ext2open", path],
                icon="peazip",
            ),
        )

    @staticmethod
    def menu_item(window, name, label, argv, icon=None):
        item = Nemo.MenuItem(name=f"PeaZip::{name}", label=label, icon=icon)
        item.connect("activate", PeaZipMenuProvider.launch, window, argv)
        return item

    @staticmethod
    def launch(_item, window, argv):
        try:
            Gio.Subprocess.new(argv, Gio.SubprocessFlags.NONE)
        except GLib.Error as error:
            dialog = Gtk.MessageDialog(
                transient_for=window,
                modal=True,
                message_type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.CLOSE,
                text="PeaZip を起動できませんでした",
            )
            dialog.format_secondary_text(error.message)
            dialog.connect("response", lambda dialog, _response: dialog.destroy())
            dialog.show()
