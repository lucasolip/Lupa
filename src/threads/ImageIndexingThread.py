import hashlib
from collections.abc import Iterable
from pathlib import Path
from threading import Lock

from PIL import Image
import numpy as np
import onnxruntime as ort
from VectorDatabase import VectorDatabase

from PySide6.QtCore import QSettings, QThread, Signal


class IndexingThread(QThread):
    """Encodes and inserts new images into the CLIP LanceDB table."""
    progress = Signal(int, int)
    finished = Signal(int)
    error = Signal(str)
    warning = Signal(str)

    INSERT_BATCH_SIZE = 512
    PROGRESS_INTERVAL = 256

    def __init__(self, model_session: ort.InferenceSession, db: VectorDatabase,
                 image_paths: Iterable[str], image_count: int,
                 onnx_lock: Lock, settings: QSettings):
        super().__init__()
        self.model_session = model_session
        self.db = db
        self.image_paths = image_paths
        self.image_count = image_count
        self.onnx_lock = onnx_lock
        self.stopped = False
        self.settings = settings
        self.thumb_cache_dir = Path.home() / ".cache" / "Lupa" / "thumbnails"

    def stop(self):
        self.stopped = True

    def preprocess_image(self, path: str) -> np.ndarray | None:
        try:
            with Image.open(path) as img:
                img.draft("RGB", (224, 224))
                img = img.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
                img_np = np.array(img, dtype=np.float32) / 255.0
                img_np = (img_np - 0.5) / 0.5
                return img_np.transpose(2, 0, 1)
        except (OSError, ValueError):
            return None

    def get_image_embeddings(self, images: np.ndarray) -> np.ndarray:
        onnx_inputs = {
            "input_ids": np.zeros((1, 64), dtype=np.int64),
            "pixel_values": images
        }
        with self.onnx_lock:
            outputs = self.model_session.run(None, onnx_inputs)
        image_embeddings = outputs[3]
        return image_embeddings / np.linalg.norm(image_embeddings, axis=-1, keepdims=True)

    def run(self):
        try:
            existing = self.db.get_distinct(self.db.table, "path")
            batch = []
            batch_paths = []
            images = []
            scanned = 0
            encoded = 0
            skipped = 0
            batch_size = max(1, self.settings.value("batch_size", 8, type=int))

            def flush_embeddings():
                nonlocal encoded, batch
                features = self.get_image_embeddings(np.stack(images))
                for path, embedding in zip(batch_paths, features):
                    batch.append({
                        "path": path,
                        "vector": embedding,
                        "people": []
                    })
                encoded += len(batch_paths)
                batch_paths.clear()
                images.clear()
                if len(batch) >= self.INSERT_BATCH_SIZE:
                    self.db.table.add(batch)
                    batch.clear()

            for image_path in self.image_paths:
                if self.stopped:
                    return
                scanned += 1
                path = str(image_path)
                if path not in existing:
                    existing.add(path)
                    try:
                        picture = Path(path)
                        cache_key = hashlib.blake2b(
                            f"{picture}:{picture.stat().st_mtime}".encode(),
                            digest_size=16,
                        ).hexdigest()
                        cached_thumb = self.thumb_cache_dir / f"{cache_key}.png"
                        target_path = str(cached_thumb if cached_thumb.exists() else picture)
                        image = self.preprocess_image(target_path)
                    except OSError:
                        image = None

                    if image is None:
                        skipped += 1
                    else:
                        batch_paths.append(path)
                        images.append(image)
                        if len(images) >= batch_size:
                            flush_embeddings()

                if scanned % self.PROGRESS_INTERVAL == 0 or scanned == self.image_count:
                    self.progress.emit(scanned, self.image_count)

            if images:
                flush_embeddings()
            if batch:
                self.db.table.add(batch)

            self.finished.emit(encoded)
            if skipped:
                self.warning.emit(f"Skipped {skipped} image(s) that could not be loaded.")
        except Exception as error:
            self.error.emit(str(error))
