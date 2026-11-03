import ctypes
from ctypes import wintypes
import os
import tkinter as tk
from tkinter import filedialog
import shutil
import subprocess
import psutil
from tkinter import ttk
import tempfile
import sys


def read_config(config_file):
    config_file = open(config_file, 'r')
    config = config_file.read()
    config_file.close()
    config_line = config.split(chr(10))

    config_arg = []
    config_val = []
    for line in config_line:
        line_value = line.split(";")
        print(line_value)
        if line_value[0] != '':
            config_arg.append(line_value[0])
            config_val.append(line_value[1])
    return config_arg, config_val

def argument_of(config, argument):
    return config[1][config[0].index(argument)]

def write_setup_config(temp, drive, game):
    marker_file = open(os.path.join(temp, "Game_Disc_Backupper_installer.txt"), "w")
    marker_file.write(
        "disc_drive;" + drive + "\n" + "game_name;" + game)
    marker_file.close()



config_file = "config.txt"
#config = read_config(config_file)

cwd_drive = os.getcwd()[0] # drive letter of disc drive
data_folder = "data"
#game_name = argument_of(config,"game_name")

temp_dir = tempfile.gettempdir()
print(temp_dir)




class setup:
    def __init__(self, root):
        self.root = root
        root.title("Setup")
        root.geometry("230x120")

        self.label_zip_finished = tk.Label(root, text="Preparing installation \n Please wait.")
        self.label_zip_finished.place(x=15, y=15, width=200, height=90)


if __name__ == "__main__":
    root = tk.Tk()
    app = setup(root)
    root.mainloop()