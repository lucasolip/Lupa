import onnxruntime as ort
from tokenizers import Tokenizer
from insightface.app import FaceAnalysis
import sys

from PySide6.QtCore import QThread, Signal

class ModelLoaderThread(QThread):
    """Loads the CLIP model without blocking the UI."""
    semantic_loaded = Signal(object, object)
    semantic_error = Signal(str)
    face_loaded = Signal(object)
    face_error = Signal(str)

    def run(self):
        try:
            providers = ort.get_available_providers()
        except Exception as e:
            if sys.stdout:
                print(f"Error getting ONNX Runtime providers: {e}")
            self.semantic_error.emit(str(e))
            self.face_error.emit(str(e))
            return

        model_session = None
        tokenizer = None
        semantic_error = None

        try:
            tokenizer = Tokenizer.from_file("./models/tokenizer.json")
            tokenizer.enable_padding(pad_id=1, length=64)
            tokenizer.enable_truncation(max_length=64)
            model_session = ort.InferenceSession("./models/model.onnx", providers=providers)
        except Exception as e:
            if sys.stdout:
                print(f"Error loading semantic model: {e}")
            semantic_error = str(e)

        try:
            detector = FaceAnalysis(
                name="buffalo_sc",
                root="./",
                allowed_modules=["detection", "recognition"],
                providers=providers
            )
            detector.prepare(ctx_id=0, det_size=(640, 640))
            self.face_loaded.emit(detector)
        except Exception as e:
            if sys.stdout:
                print(f"Error loading face detector: {e}")
            self.face_error.emit(str(e))

        if semantic_error is not None:
            self.semantic_error.emit(semantic_error)
        else:
            self.semantic_loaded.emit(model_session, tokenizer)