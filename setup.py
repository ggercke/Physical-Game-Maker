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

def write_setup_config(folder, drive, game, disc_number):
    marker_file = open(os.path.join(folder, setup_config_file), "w")
    marker_file.write("disc_drive;" + drive + "\n" + "game_name;" + game + "\n" + "disc_number;" + str(disc_number) + "\n")
    marker_file.close()

def check_start():
    if disc_number == 0:
        copy_and_start_unzipper(temp_dir, cwd_drive, game_name, disc_number)
    elif os.path.isdir(programm_folder):
        start_unzipper(os.listdir(programm_folder))
    else:
        app.label["text"] = "Please start setup from disc 1."
        app.button_start.configure(text="Close", command=abort)
        app.root.update()

def abort():
    app.root.destroy()

def copy_and_start_unzipper(temp, drive, game, disc_number):
    if os.path.isdir(programm_folder):
        shutil.rmtree(programm_folder)

    # Copies the files that are needed for installation into the temporary programm folder
    os.mkdir(programm_folder)
    write_setup_config(programm_folder, drive, game, disc_number)
    shutil.copy(os.path.join(data_folder, "unzipper.exe"), programm_folder)
    shutil.copy(os.path.join(data_folder, "7z.exe"), programm_folder)

    if "image.png" in os.listdir(data_folder):
        shutil.copy(os.path.join(data_folder, "image.png"), programm_folder)
    start_unzipper(os.listdir(programm_folder))

def start_unzipper(files):
    if "unzipper.exe" in files and "7z.exe" in files:
        subprocess.Popen(os.path.join(programm_folder, "unzipper.exe"), cwd=programm_folder)  # start the unzipper ??????????????????????????
        app.root.destroy()  # exit setup script
    else:
        if disc_number > 0:
            app.label["text"] = "Please start setup from disc 1."
            app.button_start.configure(text="CLose", command=abort)
            app.root.update()

##############################################################################################

cwd_drive = os.getcwd()[0] # drive letter of disc drive
data_folder = "data"

config_file = os.path.join(data_folder, "config.txt")
config = read_config(config_file)


game_name = argument_of(config,"game_name")
disc_number = int(argument_of(config, "disc_number"))

temp_dir = tempfile.gettempdir()
#print(temp_dir)
programm_folder = os.path.join(temp_dir, "Physical_Game_Maker_Installer")
setup_config_file = "setup_config.txt"

#################################################################################################################

class setup:
    def __init__(self, root):
        self.root = root
        root.title("Setup")
        root.geometry("230x150")

        self.label = tk.Label(root, text=f"Setup for \n {game_name}")
        self.label.place(x=15, y=15, width=200, height=90)

        self.button_start = tk.Button(root, text="Start", command=self.on_button_start)
        self.button_start.place(x=67, y=100, width=96, height=32)

    def on_button_start(self):
        check_start()

if __name__ == "__main__":

    root = tk.Tk()
    app = setup(root)
    root.mainloop()