import os
import json
import joblib
from typing import Optional, Dict, Any
from app.config import settings
from app.utils.logger import logger

class ModelManager:
    _instance: Optional["ModelManager"] = None

    def __init__(self):
        self.clf_model = None
        self.reg_model = None
        self.metadata: Dict[str, Any] = {}
        self.is_loaded = False
        self.load_models()

    @classmethod
    def get_instance(cls) -> "ModelManager":
        if cls._instance is None:
            cls._instance = ModelManager()
        return cls._instance

    def load_models(self):
        clf_path = os.path.join(settings.MODEL_DIR, "traffic_classifier.joblib")
        reg_path = os.path.join(settings.MODEL_DIR, "travel_time_regressor.joblib")
        meta_path = os.path.join(settings.MODEL_DIR, "model_meta.json")

        if os.path.exists(clf_path) and os.path.exists(reg_path) and os.path.exists(meta_path):
            try:
                logger.info(f"Loading ML models from {settings.MODEL_DIR}...")
                self.clf_model = joblib.load(clf_path)
                self.reg_model = joblib.load(reg_path)
                with open(meta_path, "r") as f:
                    self.metadata = json.load(f)
                self.is_loaded = True
                logger.info("ML Models successfully loaded into memory.")
            except Exception as e:
                logger.error(f"Failed to load ML models: {e}")
                self.is_loaded = False
        else:
            logger.warning("ML models not found in model directory. Please run `python -m app.ml.train` to train the models.")
            self.is_loaded = False

    def reload(self):
        self.load_models()

model_manager = ModelManager.get_instance()
