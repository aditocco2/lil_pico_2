import os
import sys
from pathlib import Path

# Change this to your songs to join in order
input_files = [

    # vocal
    "morbing_intro.txt", "morbing_chorus_1.txt",
    "morbing_verse_1.txt", "morbing_chorus_2.txt",
    "morbing_verse_2.txt", "morbing_chorus_3.txt",
    "morbing_intro.txt",

    "morbing_inst_loop_simple.txt", # intro
    "morbing_inst_loop_complex.txt", # chorus 1
    "morbing_inst_loop_complex.txt",
    "morbing_inst_loop_simple.txt", # verse 1
    "morbing_inst_loop_simple.txt",
    "morbing_inst_loop_simple.txt",
    "morbing_inst_loop_complex.txt", # chorus 2
    "morbing_inst_loop_complex.txt",
    "morbing_inst_loop_simple.txt", # verse 2
    "morbing_inst_loop_simple.txt",
    "morbing_inst_loop_simple.txt",
    "morbing_inst_loop_complex.txt", # chorus 3
    "morbing_inst_loop_complex.txt",
    "morbing_inst_loop_simple.txt" # outro

]
output_file = "morbing.txt"

# Or call it from the command line
# Example: py join_songs.py morbing_intro.txt morbing_chorus.txt morbing.txt 

# (repeating choruses is fine)

if len(sys.argv) >= 3:
    output_file = sys.argv[-1]
    input_files = sys.argv[1:-1]

text = ""

separator = "\n" + "-" * 50 + "\n"

# read all input files one by one and accumulate
for input_file in input_files:
    text = text + separator + input_file + separator
    with open(input_file, "r") as f:
        text = text + f.read()

# spit out the finished product
with open(output_file, "w") as f:
    f.write(text)

print(f"Combined {input_files} into {output_file}")
