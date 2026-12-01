from importlib.util import find_spec
from pathlib import Path

import torch
from ultralytics import YOLO
from ultralytics.utils import YAML


class ObjectDetector:

    def __init__(self):
        project_root = Path(__file__).resolve().parents[1]
        openvino_model = project_root / "yolo26n_openvino_model"
        cuda_available = torch.cuda.is_available()
        self.use_openvino = (
            not cuda_available
            and (openvino_model / "yolo26n.xml").is_file()
            and (openvino_model / "yolo26n.bin").is_file()
            and (openvino_model / "metadata.yaml").is_file()
            and find_spec("openvino") is not None
        )
        weights = openvino_model if self.use_openvino else project_root / "yolo26n.pt"
        self.model = YOLO(str(weights), task="detect")
        self.device = "cuda:0" if cuda_available else "cpu"
        self.names = (
            YAML.load(openvino_model / "metadata.yaml")["names"]
            if self.use_openvino
            else self.model.names
        )

    def get_classes(self):
        return list(self.names.values())

    def detect(self, frame):
        return self.detect_batch([frame])[0]

    def detect_batch(self, frames):
        results = self.model(frames, device=self.device, verbose=False)
        return [self._parse_result(result) for result in results]

    def _parse_result(self, result):
        detections = []

        for box in result.boxes.cpu():
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            object_name = self.names[class_id]

            detections.append({
                "object": object_name,
                "confidence": confidence,
                "box": box.xyxy[0].tolist()
            })

        return detections
