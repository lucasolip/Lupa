from dataclasses import dataclass

from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt
from PySide6.QtGui import QIcon


@dataclass
class ImageEntry:
    path: str
    name: str
    icon: QIcon | None


class GalleryListModel(QAbstractListModel):
    def __init__(self, placeholder_icon: QIcon, parent=None):
        super().__init__(parent)
        self.entries: list[ImageEntry] = []
        self.placeholder_icon = placeholder_icon

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.entries)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.entries):
            return None
        entry = self.entries[index.row()]
        if role == Qt.ItemDataRole.DisplayRole:
            return entry.name
        if role == Qt.ItemDataRole.DecorationRole:
            return entry.icon or self.placeholder_icon
        if role == Qt.ItemDataRole.UserRole:
            return str(entry.path)
        return None

    def set_entries(self, entries: list[ImageEntry]):
        self.beginResetModel()
        self.entries = entries
        self.endResetModel()

    def append_entries(self, entries: list[ImageEntry]):
        if not entries:
            return
        first = len(self.entries)
        self.beginInsertRows(QModelIndex(), first, first + len(entries) - 1)
        self.entries.extend(entries)
        self.endInsertRows()

    def notify_row_changed(self, row: int):
        index = self.index(row, 0)
        self.dataChanged.emit(index, index, [Qt.ItemDataRole.DecorationRole])
