import cv2

class VideoLoader:

    def __init__(self, video_path):
        self.video = cv2.VideoCapture(video_path)

        self.fps = self.video.get(cv2.CAP_PROP_FPS)
        self.total_frames = self.video.get(
            cv2.CAP_PROP_FRAME_COUNT
        )

        if not self.video.isOpened() or not self.fps > 0 or not self.total_frames > 0:
            self.close()
            raise ValueError("Não foi possível abrir ou ler o vídeo selecionado.")

        self.duration = self.total_frames / self.fps

    def get_frames(self, interval=1):
        frame_interval = max(1, int(self.fps * interval))

        while True:
            current_frame = int(
                self.video.get(cv2.CAP_PROP_POS_FRAMES)
            )

            success, frame = self.video.read()

            if not success:
                if current_frame == 0:
                    raise ValueError("Não foi possível ler os quadros do vídeo.")
                break

            if current_frame % frame_interval == 0:
                timestamp = current_frame / self.fps

                yield timestamp, frame

    def close(self):
        self.video.release()
