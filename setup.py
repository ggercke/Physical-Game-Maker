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

def write_setup_config(temp, drive, game, disc_number):
    marker_file = open(temp + "\\Game_Disc_Backupper_installer.txt", "w")
    marker_file.write("disc_drive;" + drive + "\n" + "game_name;" + game + "\n" + "disc_number;" + disc_number + "\n")
    marker_file.close()




cwd_drive = os.getcwd()[0] # drive letter of disc drive
data_folder = "data"

config_file = data_folder + "\\config.txt"
config = read_config(config_file)


game_name = argument_of(config,"game_name")
disc_number = argument_of(config, "disc_number")

temp_dir = tempfile.gettempdir()
print(temp_dir)



def copy_and_start_unzipper(temp, drive, game, disc_number):
    write_setup_config(temp, drive, game, disc_number)
    shutil.copy(data_folder + "\\unzipper.exe", temp)
    shutil.copy(data_folder + "\\7z.exe", temp)
    files = os.listdir(temp)
    if "unzipper.exe" in files and "7z.exe" in files:

        subprocess.run(temp + "\\unzipper.exe", stdin=None, stdout=None, stderr=None, close_fds=True)  # start the unzipper
        app.root.destroy()  # exit setup script


class setup:
    def __init__(self, root):
        self.root = root
        root.title("Setup")
        root.geometry("230x120")


        self.label = tk.Label(root, text=f"Setup for \n {game_name}")
        self.label.place(x=15, y=15, width=200, height=90)


        self.button_start = tk.Button(root, text="start", command=self.on_button_start)
        self.button_start.place(x=67, y=70, width=96, height=32)

    def on_button_start(self):
        copy_and_start_unzipper(temp_dir, cwd_drive, game_name, disc_number)


if __name__ == "__main__":

    #is_admin()

    root = tk.Tk()
    app = setup(root)
    root.mainloop()