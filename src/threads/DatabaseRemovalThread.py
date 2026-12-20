from PySide6.QtCore import QThread

from VectorDatabase import VectorDatabase


class DatabaseRemovalThread(QThread):
    def __init__(self, db: VectorDatabase, paths: list[str], workers: list):
        super().__init__()
        self.db = db
        self.paths = paths
        self.workers = workers
        self.error_message: str | None = None

    def run(self):
        try:
            for worker in self.workers:
                if worker and worker.isRunning():
                    worker.stop()
            for worker in self.workers:
                if worker:
                    worker.wait()
            if self.paths:
                self.db.remove_images(self.paths)
        except Exception as error:
            self.error_message = str(error)
