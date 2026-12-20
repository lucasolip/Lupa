import os
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from threads.thumbnails import VALID_EXTENSIONS


class ScannerThread(QThread):
    items_found = Signal(list)
    progress = Signal(int)
    done = Signal(int, int)

    BATCH_SIZE = 1024
    PROGRESS_INTERVAL = 1000

    def __init__(self, root_path: Path):
        super().__init__()
        self.root_path = root_path
        self.count = 0
        self.errors = 0

    def run(self):
        pending = []
        stack = []
        try:
            stack.append((self.root_path, os.scandir(self.root_path)))
        except OSError:
            self.errors += 1

        while stack:
            current_path, entries = stack[-1]
            try:
                entry = next(entries)
            except StopIteration:
                entries.close()
                stack.pop()
                continue
            except OSError:
                self.errors += 1
                entries.close()
                stack.pop()
                continue

            item_path = Path(entry.path)
            try:
                if entry.is_dir(follow_symlinks=False):
                    pending.append(("folder", item_path, current_path))
                    try:
                        stack.append((item_path, os.scandir(item_path)))
                    except OSError:
                        self.errors += 1
                elif (entry.is_file()
                      and item_path.suffix.lower() in VALID_EXTENSIONS):
                    pending.append(("image", item_path, current_path))
                    self.count += 1
                    if self.count % self.PROGRESS_INTERVAL == 0:
                        self.progress.emit(self.count)
            except OSError:
                self.errors += 1

            if len(pending) >= self.BATCH_SIZE:
                self.items_found.emit(pending)
                pending = []

        if pending:
            self.items_found.emit(pending)
        self.done.emit(self.count, self.errors)
