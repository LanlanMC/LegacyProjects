import re
from time import process_time
from subprocess import Popen, DEVNULL, PIPE

import numpy as np


def get_audio_info(audio_file) -> dict:
    # Get audio info
    print("Obtaining audio information...", end="")
    cmd = ["ffmpeg", "-hide_banner", "-i", audio_file]
    popen_params = {"bufsize": 10 ** 5, "stdout": PIPE,
                    "stderr": PIPE, "stdin": DEVNULL}

    proc = Popen(cmd, **popen_params)

    duration = 0
    sr = 48000
    for line in proc.communicate()[1].decode("utf8", errors="ignore").splitlines()[1:]:
        if line.startswith("  Duration:"):
            time_raw_string = line.split("Duration: ")[-1]
            match_duration = re.search(r"(\d\d:\d\d:\d\d.\d\d)", time_raw_string)
            time = match_duration.group(1)
            if isinstance(time, str):
                time = [float(part.replace(",", ".")) for part in time.split(":")]
            duration = sum(mult * part for mult, part in zip((1, 60, 3600), reversed(time)))

        try:
            sr = int(re.search(r" (\d+) Hz", line).group(1))
        except (AttributeError, ValueError):
            pass

    proc.terminate()
    del proc
    print(f"Done")

    return {"duration": duration, "sample_rate": sr, "samples": int(duration * sr), "file": audio_file}


def read_audio(audio_info) -> np.ndarray:
    audio_file = audio_info["file"]

    # Attempt to read the audio file
    print(f'\nTry to read audio from file: "{audio_file}"')
    print("Reading audio...", end="")
    begin = process_time()
    bufsize = max(int(audio_info["sample_rate"] * audio_info["duration"]) + 1, 96000)
    cmd = ["ffmpeg",
           "-i", audio_file,
           "-vn",
           "-loglevel", "error",
           "-f", "s32le",
           "-c:a", "pcm_s32le",
           "-ar", f"{audio_info['sample_rate']:d}",
           "-ac", "2",
           "-"]
    popen_params = {"bufsize": bufsize, "stdout": PIPE,
                    "stderr": PIPE, "stdin": DEVNULL}

    proc = Popen(cmd, **popen_params)
    chunk_size = int(round(bufsize))
    result = (np.frombuffer(proc.stdout.read(chunk_size * 8), dtype=np.int32) / 2147483648).reshape((-1, 2))
    buffer = np.concatenate((result, np.zeros((chunk_size - len(result), 2), dtype=result.dtype)))
    buffer_start_frame = max(0, 1 - bufsize // 2)
    positions = np.linspace(0, int(audio_info["samples"]), int(audio_info["samples"]) // 96000 + 2, endpoint=True, dtype=int)

    proc.terminate()
    del proc

    results = []
    for i in range(int(audio_info["samples"]) // 96000 + 1):
        timings = (1.0 / audio_info['sample_rate']) * np.arange(positions[i], positions[i + 1])
        in_time = (timings >= 0) & (timings < audio_info["duration"])
        result = np.zeros((len(timings), 2))
        result[in_time] = buffer[np.round((audio_info["sample_rate"] * timings)).astype(int)[in_time] - buffer_start_frame]
        results.append(result)
    audio = np.vstack(results)
    print(f"Done in {process_time() - begin:.3f} s")
    return audio
