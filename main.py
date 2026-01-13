import math
import os
import subprocess

from environments import *

def get_ff_full_path(name: str) -> str:
    if FFMPEG_DIR == "":
        return name
    return f'{FFMPEG_DIR}\\{name}'

FFPROBE = get_ff_full_path("ffprobe")
FFMPEG = get_ff_full_path("ffmpeg")

def get_output_file(input_file: str) -> str:
    output_file = ""
    head, tail = os.path.split(input_file)
    filename, file_extension = os.path.splitext(input_file)
    onlyfilename = tail.rstrip(file_extension)
    output_filename = f"{onlyfilename}_2{file_extension}"

    if OUTPUT_DIR == "":
        dir2 = input("Enter the output directory (if blank, it will be same as input dir): ")

        if dir2 == "":
            output_file = f"{head}\\{output_filename}"
        else:
            dir2 = dir2.rstrip("\\")
            output_file = f"{dir2}\\{output_filename}"
    else:
        output_file = f"{OUTPUT_DIR}\\{output_filename}"

    return output_file

def get_video_duration(path: str) -> float:
    cmd = [
        FFPROBE,
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        path
    ]
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
        shell=True
    )
    return float(result.stdout.strip())

def timelapse(input_file: str, output_file: str, output_duration: int):

    current_duration = get_video_duration(input_file)
    print(f"Found current duration {current_duration:.2f} seconds")

    speedup = math.floor(current_duration / output_duration)
    if speedup < 1:
        speedup = 1

    print(f"Processing conversion with speedup {speedup}x")

    ffmpeg_cmd = [
        FFMPEG,
        "-hide_banner",
        "-v", "warning",
        "-i", input_file,
        # "-crf", "23",
        "-filter:v", f"setpts=PTS/{speedup}",
        "-an", # "-filter:a", f"atempo={speedup}",
        output_file
    ]

    subprocess.run(ffmpeg_cmd, check=True, shell=True)

    head, tail = os.path.split(output_file)
    print(f"Done! File '{tail}' written successfully.")

def compress(input_file: str, output_file: str, using_crf: bool = True, scale: str = ""):
    ffmpeg_cmd = [
        FFMPEG,
        "-i",
        input_file
    ]

    if using_crf:
        ffmpeg_cmd.append("-crf")
        ffmpeg_cmd.append("30")

    if scale != "":
        ffmpeg_cmd.append("-vf")
        ffmpeg_cmd.append(f"scale={scale}")

    ffmpeg_cmd.append(output_file)

    subprocess.run(ffmpeg_cmd, check=True, shell=True)
    
    head, tail = os.path.split(output_file)
    print(f"Done! File '{tail}' written successfully.")

def main():
    while True:
        print("Timelap v26.1.14") # Initial: v26.1.14
        print("*Tip: Before start, Please make sure insert ffmpeg files in this working directory, or specify the directory which FFmpeg exists in 'environments.py'.\n")
        print("====================")
        print("1. Time Lapse")
        print("2. Compress")
        print("3. Exit")
        print("====================\n")

        option = int(input("Enter the number: "))

        if option == 1:
            os.system("cls")
            input_file = input("Enter the input file path: ")
            output_file = get_output_file(input_file)
            duration = 30
            duration_raw = input("Enter the duration (if blank, 30 as default): ")

            if duration_raw != "":
                duration = int(duration_raw)

            timelapse(input_file, output_file, duration)
            input("")

        elif option == 2:
            os.system("cls")

            input_file = input("Enter the input file path: ")
            output_file = get_output_file(input_file)
            using_crf = True
            resolution = input("Enter the target scale (if blank, original / ex: 1920x1080): ")
            # TODO: google search 'ffmpeg target file size'
            # https://stackoverflow.com/questions/29082422/ffmpeg-video-compression-specific-file-size
            # https://unix.stackexchange.com/questions/520597/how-to-reduce-the-size-of-a-video-to-a-target-size
            file_size_raw = ""
            #file_size_raw = input("Enter the target file size (if blank, no compress / type: MB): ")
            file_size = 0

            if file_size_raw != "":
                file_size = int(file_size_raw) * 1 # size type: MB
            if input("using CRF? if use, more compressed (Y/N): ").strip().lower() == "n":
                using_crf = False
            
            compress(input_file, output_file, using_crf, resolution)
            input("")

        elif option == 3:
            return

        os.system("cls")

main()