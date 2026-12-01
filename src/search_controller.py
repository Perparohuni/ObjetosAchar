from itertools import islice

from src.clip_extractor import ClipExtractor
from src.search_engine import SearchEngine
from src.video_loader import VideoLoader


class SearchController:
    def __init__(self, detector):
        self.detector = detector
        self.clip_extractor = ClipExtractor()

    def search_video(self, video_path, target):
        loader = VideoLoader(video_path)
        engine = SearchEngine(target)
        timestamps = []

        try:
            sampled_frames = loader.get_frames(interval=0.3)
            while batch := list(islice(sampled_frames, 4)):
                batch_timestamps, frames = zip(*batch)
                batch_detections = self.detector.detect_batch(list(frames))
                for timestamp, detections in zip(
                    batch_timestamps, batch_detections, strict=True
                ):
                    if engine.search(timestamp, detections):
                        timestamps.append(timestamp)

            groups = self.clip_extractor.group_timestamps(timestamps)
            return self.clip_extractor.merge_intervals(groups, loader.duration)
        finally:
            loader.close()
