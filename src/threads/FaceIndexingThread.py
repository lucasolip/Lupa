import json
from collections.abc import Iterable
from threading import Lock
import uuid
from PIL import Image
import numpy as np
from insightface.app import FaceAnalysis
from VectorDatabase import VectorDatabase

from PySide6.QtCore import QThread, Signal

class FaceIndexingThread(QThread):
    progress = Signal(int, int)
    finished = Signal(int)
    error = Signal(str)

    def __init__(self, db: VectorDatabase, detector: FaceAnalysis, onnx_lock: Lock,
                 image_paths: Iterable[str], image_count: int):
        super().__init__()
        self.db : VectorDatabase = db
        self.onnx_lock : Lock = onnx_lock
        self.image_paths = image_paths
        self.image_count = image_count
        self.detection_size = (640, 640)
        self.detector : FaceAnalysis = detector
        self.stopped = False

    def stop(self):
        self.stopped = True

    def run(self):
        try:
            # Only process images not yet scanned for faces.
            existing = self.db.get_distinct(self.db.face_table, "image_path")

            if self.image_count == 0:
                self.finished.emit(0)
                return

            faces_found = 0
            scanned = 0
            batch = []
            batch_size = 512

            for path in self.image_paths:
                if self.stopped:
                    return
                scanned += 1
                path = str(path)
                if path in existing:
                    if scanned % 256 == 0 or scanned == self.image_count:
                        self.progress.emit(scanned, self.image_count)
                    continue
                existing.add(path)
                try:
                    with Image.open(path) as img:
                        original_width, original_height = img.size
                        img.draft("RGB", self.detection_size)
                        # InsightFace expects a BGR numpy array (OpenCV convention).
                        img = img.convert("RGB").resize(self.detection_size)
                        img_bgr = np.array(img)[:, :, ::-1][:, :, :3] # Convert RGB to BGR and ensure 3 channels
                        with self.onnx_lock:
                            faces = self.detector.get(img_bgr)
                except Exception as e:
                    print("Exception while loading and detecting faces: ", e)
                    if scanned % 256 == 0 or scanned == self.image_count:
                        self.progress.emit(scanned, self.image_count)
                    continue
                if not faces:
                        # Mark image as scanned with no faces found
                        batch.append({
                            "face_id":     str(uuid.uuid4()),
                            "image_path":  path,
                            "bbox":        json.dumps([]),
                            "person_name": "",
                            "cluster_id":  -2,
                            "vector":      [0.0] * 512
                        })
                else:
                    for face in faces:
                        x1, y1, x2, y2 = face.bbox

                        # Scale from detection space back to original image space
                        scale_x = original_width / self.detection_size[0]
                        scale_y = original_height / self.detection_size[1]
                        x1 = int(x1 * scale_x)
                        y1 = int(y1 * scale_y)
                        x2 = int(x2 * scale_x)
                        y2 = int(y2 * scale_y)

                        with self.onnx_lock:
                            embedding = face.normed_embedding.tolist()
                        batch.append({
                            "face_id":     str(uuid.uuid4()),
                            "image_path":  path,
                            "bbox":        json.dumps([x1, y1, x2, y2]),
                            "person_name": "",
                            "cluster_id":  -2,
                            "vector":      embedding  # 512-d L2-normalised
                        })
                        faces_found += 1

                if len(batch) >= batch_size:
                    self.db.face_table.add(batch)
                    batch = []
                if scanned % 256 == 0 or scanned == self.image_count:
                    self.progress.emit(scanned, self.image_count)

            if batch:
                self.db.face_table.add(batch)
                batch = []

            self.finished.emit(faces_found)

        except Exception as e:
            print(f"Error indexing faces: {e}")
            self.error.emit(str(e))