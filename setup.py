import ctypes
from ctypes import wintypes
import os
import tkinter as tk
from tkinter import filedialog
import shutil
import subprocess
from tkinter import ttk
import tempfile
import sys
import stat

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
    file = os.path.join(folder, setup_config_file)
    append_to_config(file, "disc_drive", drive)
    append_to_config(file, "game_name", game)
    append_to_config(file, "disc_number", str(disc_number))
    append_to_config(file, "game_progress", str(0))


def append_to_config(config_file,config_argument, config_value):
    file = open(config_file, "a")
    file.write(config_argument + ";" + str(config_value) + "\n")
    file.close()


def delete_from_config(config_file, config_argument):
    # from https://www.geeksforgeeks.org/python/how-to-delete-data-from-file-in-python/
    with open(config_file, "r+") as file:
        lines = [line for line in file if not config_argument in line]
        file.seek(0)
        file.writelines(lines)
        file.truncate()

def check_start():
    if disc_number == 0:
        copy_and_start_unzipper(programm_folder, cwd_drive, game_name, disc_number)
    elif os.path.isdir(programm_folder):
        setup_config = read_config(os.path.join(programm_folder, setup_config_file))
        if argument_of(setup_config, "disc_drive") != cwd_drive:    # correct the disc drive letter, if setup is resumed from a different drive
            delete_from_config(os.path.join(programm_folder,setup_config_file), "disc_drive")
            append_to_config(os.path.join(programm_folder,setup_config_file), "disc_drive", cwd_drive)
            print("hallo")
            print(cwd_drive)

        start_unzipper(os.listdir(programm_folder))
    else:
        app.label["text"] = "Please start setup from disc 1."
        app.button_start.configure(text="Close", command=abort)
        app.root.update()

def abort():
    app.root.destroy()



def onerror(func, path, exc_info):
    """
    Source - https://stackoverflow.com/a/2656405
    Posted by Justin Peel, modified by community. See post 'Timeline' for change history
    Retrieved 2026-11-18, License - CC BY-SA 4.0

    Error handler for ``shutil.rmtree``.

    If the error is due to an access error (read only file)
    it attempts to add write permission and then retries.

    If the error is for another reason it re-raises the error.

    Usage : ``shutil.rmtree(path, onerror=onerror)``
    """
    # Is the error an access error?
    if not os.access(path, os.W_OK):
        os.chmod(path, stat.S_IWUSR)
        func(path)
    else:
        raise


def copy_and_start_unzipper(temp, drive, game, disc_number):
    if os.path.isdir(temp):
        shutil.rmtree(temp, onerror=onerror)
        print("removed old installer folder from temp.")

    # Copies the files that are needed for installation into the temporary programm folder
    os.mkdir(temp)
    write_setup_config(temp, drive, game, disc_number)
    shutil.copy(os.path.join(data_folder, "unzipper.exe"), temp)
    shutil.copy(os.path.join(data_folder, "7z.exe"), temp)

    if "image.png" in os.listdir(data_folder):
        shutil.copy(os.path.join(data_folder, "image.png"), temp)
    start_unzipper(os.listdir(temp))

def start_unzipper(files):
    if "unzipper.exe" in files and "7z.exe" in files:
        subprocess.Popen(os.path.join(programm_folder, "unzipper.exe"), cwd=programm_folder)  # start the unzipper ??????????????????????????
        app.root.destroy()  # exit setup script
    else:
        if disc_number > 0:
            app.label["text"] = "Please start setup from disc 1."
            app.button_start.configure(text="Close", command=abort)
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