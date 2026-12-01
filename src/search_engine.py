class SearchEngine:

    def __init__(self, target):
        self.target = target

    def search(self, timestamp, detections):

        matches = []

        for detection in detections:

            if detection["object"] == self.target:

                matches.append({
                    "timestamp": timestamp,
                    "confidence": detection["confidence"],
                    "box": detection["box"]
                })

        return matches
