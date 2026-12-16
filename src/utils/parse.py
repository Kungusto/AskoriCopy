from typing import Literal

class AsmlyParser:
    def parse_asmly_json(
        self,
        response,
        task: Literal["transcribe", "diarize"] = "transcribe",
        response_format: Literal["json", "text", "srt", "verbose_json", "vtt"] = "json",
    ) -> str | dict[str, int | list | str] | None:
        """Парсит ответ AssemblyAI"""
        if task == "diarize":
            return self.format_segments(response.get("segments", None))
        match response_format:
            case "json":
                return response.get("text", None)
            case "text" | "srt" | "vtt":
                return response
            case "verbose_json":
                return self.format_segments(response.get("segments", None))

    def format_segments(self, segments: list) -> str:
        parts = []
        for segment in segments:
            match segment:
                case {"start": start, "end": end, "speaker": speaker, "text": text}:
                    # Переводим в целые числа
                    start, end = int(start) // 1000, int(end) // 1000
                    start_minutes, start_seconds = start // 60, start % 60
                    end_minutes, end_seconds = end // 60, end % 60
                    pt = (
                        f"[{start_minutes:02d}:{start_seconds:02d}"
                        " — "
                        f"{end_minutes:02d}:{end_seconds:02d}] {{{speaker}}}— {text}"
                    )
                case {"speaker": speaker, "text": text}:
                    pt = f"{{{speaker}}} — {text}"
                case {"text": text}:
                    pt = f"(Неизвестно) — {text}"
                case _:
                    pt = ""
            parts.append(pt)
        return "\n".join(parts)

    def parse_speakers(self, data: str) -> dict:
        """Получает на вход строку из пар speaker_key = speaker_name"""
        result = {}
        parsed_lines = data.split("\n")
        speakers_lines = [
            tuple(pt.split(" = "))
            for pt in parsed_lines
            if pt and len(pt.split(" = ")) == 2
        ]
        for speaker_line in speakers_lines:
            if not isinstance(speaker_line, tuple):
                continue
            speaker_key, speaker_name = speaker_line
            result[speaker_key] = speaker_name
        return result


class AssemblyAIParser:
    @staticmethod
    def parse_speakers(segments: list) -> list[dict]:
        if not segments:
            return []

        result = []
        current_speaker = segments[0]["speaker"]
        current_start = segments[0]["start"]
        current_end = segments[0]["end"]
        current_text = segments[0].get("text", "")

        for segment in segments[1:]:  # начинаем с второго сегмента
            speaker = segment["speaker"]
            if speaker != current_speaker:
                # сохраняем блок текущего спикера
                result.append(
                    {
                        "speaker": current_speaker,
                        "start": current_start,
                        "end": current_end,
                        "text": current_text,
                    }
                )
                # начинаем новый блок
                current_speaker = speaker
                current_start = segment["start"]
                current_text = segment.get("text", "")
            else:
                # продолжаем текущий блок
                current_text += "\n" + segment.get("text", "")
            current_end = segment["end"]  # всегда обновляем до конца текущего сегмента

        # добавляем последний блок
        result.append(
            {
                "speaker": current_speaker,
                "start": current_start,
                "end": current_end,
                "text": current_text,
            }
        )

        return result
