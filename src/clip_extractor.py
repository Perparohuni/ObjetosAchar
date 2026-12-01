
class ClipExtractor:

    def group_timestamps(self, timestamps, max_gap=4):
        timestamps = sorted(timestamps)

        groups = []

        for timestamp in timestamps:

            if not groups or timestamp - groups[-1][-1] > max_gap:
                groups.append([timestamp])
            else:
                groups[-1].append(timestamp)

        return groups

    def merge_intervals(self, groups, video_duration, before=1, after=1):

        intervals = []

        # Adiciona a margem antes e depois de cada grupo
        for group in groups:

            start = max(0, group[0] - before)
            end = min(video_duration, group[-1] + after)

            intervals.append([start, end])

        # Ordena os intervalos pelo início
        intervals.sort(key=lambda interval: interval[0])

        merged = []

        for interval in intervals:

            if not merged or interval[0] > merged[-1][1]:
                merged.append(interval)
            else:
                # Une intervalos sobrepostos
                merged[-1][1] = max(
                    merged[-1][1],
                    interval[1]
                )

        return merged

    def format_timestamp(self, seconds):

        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = seconds % 60

        return f"{hours:02d}:{minutes:02d}:{seconds:05.2f}"
