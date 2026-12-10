# Physical Game Maker by ggercke - setup part
# version 1.0
# Original code self developed, now improved and expanded with help of ChatGPT and Google Gemini (help annotated in functions)
#

import ctypes
from ctypes import wintypes
import os
import re
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import shutil
import subprocess
from tkinter import ttk
import tempfile
import sys
import stat
from time import sleep
# Designed with https://visualtkinter.com - paste this file into File > Import there to edit it visually


def get_drives():
    # Listet die im PC installierten Speicherlaufwerke auf.
    # Mithilfe von ChatGPT am 17.10.2026, eigene Version war langsamer
    harddisk_drives = []
    found_drives = ctypes.windll.kernel32.GetLogicalDrives()

    for i in range(26):
        if found_drives & (1 << i):
            drive = (chr(ord("A") + i))
            #print(drive)
            drive_type = ctypes.windll.kernel32.GetDriveTypeW(f"{drive}:\\")
            if drive_type == 3:
                harddisk_drives.append(drive)

    return harddisk_drives

def get_targets(drives, src, home_src):
    folder_drives = []
    folder_path = []

    for drive in drives:
        path = os.path.join(f"{drive}:\\", src)
        home_path = os.path.join(f"{drive}:\\", home_src)
        print(path)
        if os.path.isdir(path):
            folder_drives.append(drive)
            folder_path.append(path)

        elif os.path.isdir(home_path):  # Spiele im GOG-Ordner auf der Hauptfestplatte finden
            folder_drives.append(drive)
            folder_path.append(home_path)
    return folder_drives, folder_path

def next_disc():
    global config
    global disc_number
    global game_name
    config = read_config(config_file)

    print(disc_number)
    if int(argument_of(config, "disc_number")) == disc_number + 1  and argument_of(config, "game_name") == game_name and not new_disc:
        print("found next disc")
        disc_number += 1
        delete_from_config(setup_config_file, "disc_number")
        append_to_config(setup_config_file, "disc_number", disc_number)
        app.label_status_output.configure(bg="#ffffff")
        app.update()
        unzip()
    else:
        print("wrong disc")

def next_disc_dialogue():
    global disc_number
    app.label_status_output["text"] = f"Please insert disc numer {disc_number + 1} and press OK"
    app.button_start.config(text="OK", command=next_disc)
    app.label_status_output.configure(bg="#fdcc0d")
    ToolTip(app.button_start, "Check for the next disc and continue installation.")
    app.update()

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

def cover_image_check(folder):
    return "image.png" in os.listdir(folder)

def abort():
    global running
    tray_control(disc_drive, "close")
    running = False

    app.quit()
    app.destroy()
    sys.exit(0)


def tray_control(laufwerk="D", aktion="open"):
    # Opens or closes the drive tray
    # Done fully by ChatGPT
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    IOCTL_STORAGE_EJECT_MEDIA = 0x002D4808
    IOCTL_STORAGE_LOAD_MEDIA = 0x002D480C

    OPEN_EXISTING = 3
    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]

    kernel32.DeviceIoControl.restype = wintypes.BOOL
    kernel32.DeviceIoControl.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    ]

    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL




    pfad = rf"\\.\{laufwerk.upper()}:"

    handle = kernel32.CreateFileW(
        pfad,
        0xC0000000,  # GENERIC_READ | GENERIC_WRITE
        0,           # exklusiver Zugriff
        None,
        OPEN_EXISTING,
        0,
        None
    )

    if handle == INVALID_HANDLE_VALUE:
        fehler = ctypes.get_last_error()
        print(f"Optical drive can not be opened: {ctypes.FormatError(fehler)}")
        return False

    try:
        code = (
            IOCTL_STORAGE_EJECT_MEDIA
            if aktion == "open"
            else IOCTL_STORAGE_LOAD_MEDIA
        )

        rueckgabe = wintypes.DWORD()

        erfolg = kernel32.DeviceIoControl(
            handle, code, None, 0, None, 0,
            ctypes.byref(rueckgabe), None
        )

        if not erfolg:
            fehler = ctypes.get_last_error()
            print(f"command failed: {ctypes.FormatError(fehler)}")
            return False

        #print(f"command '{aktion}' send to {laufwerk}: succesfully.")
        return True

    finally:
        kernel32.CloseHandle(handle)


def make_desktop_shortcut(target_path, game):
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    shortcut_path = os.path.join(desktop, f"{game}.lnk")

    ps_command = (
        f'$ws = New-Object -ComObject WScript.Shell; '
        f'$s = $ws.CreateShortcut("{shortcut_path}"); '
        f'$s.TargetPath = "{target_path}"; '
        f'$s.Save()'
    )

    subprocess.run(["powershell", "-NoProfile", "-Command", ps_command], check=True)

#######################################################################################################################
# for initial setup

def write_setup_config(folder, drive, game, disc_number):
    file = os.path.join(folder, setup_config_file)
    append_to_config(file, "disc_drive", drive)
    append_to_config(file, "game_name", game)
    append_to_config(file, "disc_number", str(disc_number))
    append_to_config(file, "game_progress", str(0))

def check_start():
    if disc_number == 0:
        copy_and_start_unzipper(programm_folder, cwd_drive, game_name, disc_number)
    elif os.path.isdir(programm_folder):
        setup_config = read_config(os.path.join(script_folder, setup_config_file))
        if argument_of(setup_config, "disc_drive") != cwd_drive:    # correct the disc drive letter, if setup is resumed from a different drive
            delete_from_config(os.path.join(script_folder,setup_config_file), "disc_drive")
            append_to_config(os.path.join(script_folder,setup_config_file), "disc_drive", cwd_drive)
            print("hallo")
            print(cwd_drive)

        start_unzipper(os.listdir(programm_folder))
    else:
        app.label["text"] = "Please start setup from disc 1."
        app.button_start.configure(text="Close", command=abort)
        app.update()

def copy_and_start_unzipper(temp, drive, game, disc_number):
    if os.path.isdir(temp):
        shutil.rmtree(temp, onerror=onerror)
        print("removed old installer folder from temp.")

    # Copies the files that are needed for installation into the temporary programm folder
    os.mkdir(temp)
    write_setup_config(temp, drive, game, disc_number)
    shutil.copy("setup.exe", temp)
    shutil.copy(os.path.join(data_folder, "7z.exe"), temp)

    if "image.png" in os.listdir(data_folder):
        shutil.copy(os.path.join(data_folder, "image.png"), temp)
    start_unzipper(os.listdir(temp))

def start_unzipper(files):
    global running

    if "setup.exe" in files and "7z.exe" in files:
        subprocess.Popen([os.path.join(programm_folder, "setup.exe"), "-u"], cwd=programm_folder)  # start the unzipper ??????????????????????????
        running = False
        app.destroy()  # exit setup script
    else:
        if disc_number > 0:
            app.label["text"] = "Please start setup from disc 1."
            app.button_start.configure(text="Close", command=app.destroy)
            app.update()
#######################################################################################################################
def start_cleanup():
    subprocess.Popen([os.path.join(disc_drive, "setup.exe"), "-c"],cwd=disc_drive)  # start the unzipper for cleanup
    app.quit()
    app.destroy()
    sys.exit(0)

def cleanup_temp():
    temp_dir = tempfile.gettempdir()
    temp = os.path.join(temp_dir, "Physical_Game_Maker_Installer")
    if os.path.isdir(temp):
        shutil.rmtree(temp, onerror=onerror)
        print("Removed installer folder from temp.")
        app.label["text"] = "Cleaned up temporary files."
        app.button_start.configure(text="Close", command=abort, state=tk.ACTIVE)
        app.update()


#######################################################################################################################
def get_dir_size(path='.'):
    # gets the size of a file tree
    # from https://github.com/nkmk/python-snippets/blob/4da666fe6346a47e53d6728e0112378940cb5b74/notebook/os_path_getsize.py#L6-L17
    total = 0
    with os.scandir(path) as it:
        for entry in it:
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_dir():
                total += get_dir_size(entry.path)
    return total

def unzip():

    # Unzip the split and compressed zip files in /data to the chosen location
    global disc_number
    global target_folder
    global game_name
    global game_size_part

    app.label_status_output["text"] = "Preparing to unzip..."
    app.game_progress.set(game_size_part)
    app.update()

    #print(os.path.join(target_path,argument_of(config,"game_name")))
    if os.path.isdir(os.path.join(target_folder, game_name)) and disc_number == 0:  # wenn Ordner noch da ist, abbrechen
        app.label_status_output["text"] = target_folder + game_name + " is still existent on this drive. Please remove or end application."
        app.update()
    else:
        files = os.listdir(data_folder)
        print(files)
        i = 0
        n = len(files)
        for file in files:
            if ".7z" in file:  # To prevent error on e.g. image.png
                i += 1
                if disc_number == 0:  # To correct the number of displayed filed progress. Don't count the resource files.
                    app.label_status_output["text"] = "Unzipping " + str(i) + "/" + str(n-4)
                else:
                    app.label_status_output["text"] = "Unzipping " + str(i) + "/" + str(n-2)
                app.update()
                #print("Unzipping " + os.path.join(data_folder, file))
                zip_commandline(data_folder, file)


        if argument_of(config, "last_disc") == "1":
            print("open drive")
            tray_control(disc_drive, "open")
            app.label_status_output["text"] = "All files extracted."

            app.game_progress.set(100)
            app.button_start.configure(state=tk.DISABLED)
            app.update()
            make_desktop_shortcut(os.path.join(target_folder, game_name, exe_path), game_name)
            start_cleanup()

        else:
            tray_control(disc_drive, "open")
            disc_number = int(argument_of(config, "disc_number"))
            game_size_part += int(argument_of(config, "game_size_part")) / game_size * 100
            app.game_progress.set(game_size_part)
            delete_from_config(setup_config_file, "game_progress")
            append_to_config(setup_config_file, "game_progress", int(round(game_size_part,0)))
            app.update()
            next_disc_dialogue()

def zip_commandline(data_folder, file):
    exe_path = os.path.join(script_folder, "7z.exe")
    zip_file = os.path.join(data_folder, file)
    chunk_size = os.path.getsize(zip_file)
    disc_size = argument_of(config, "disc_compressed_size")

    command = [
        exe_path,
        "x",
        zip_file,
        f"-o{target_folder}",
        "-y",
        "-bsp1",
        "-bso0"
    ]

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        creationflags=subprocess.CREATE_NO_WINDOW  # otherwise an empty cmd window pops up
    )

    buffer = ""
    last_percent = -1

    while True:
        char = process.stdout.read(1)
        if not char and process.poll() is not None:
            break
        if char:
            buffer += char
            if char == "%":
                match = re.search(r"(\d+)\s*%", buffer)
                if match:
                    percent = int(match.group(1))
                    if percent != last_percent:
                        #flush=True erzwingt sofortige Anzeige in jeder IDE (VS Code, PyCharm etc.)
                        #print(f"Fortschritt: {percent}%", flush=True)

                        # Shows the realtime progress for this zipfile, the current disc and the whole game in total - by me
                        app.zip_progress.set(percent)
                        app.progressbar_disc.step(chunk_size / int(disc_size) * (percent - last_percent))
                        app.progressbar_game.step(chunk_size / 0.8837 / game_size * (percent - last_percent))
                        app.update()

                        last_percent = percent
                buffer = ""

    return_code = process.wait()
    if return_code == 0:
        print("Fortschritt: 100% (Fertig!)", flush=True)
    else:
        # Falls 7-Zip doch einen Fehler wirft, zeigen wir den Rest des Puffers an
        print(f"Fehler (Exit-Code {return_code}): {buffer}", flush=True)

def check_drive():
    global target_drive
    global target_folder
    global game_name
    global game_size

    if app.optionmenu_drive_var != '' or alt_game_path:

        if not alt_game_path:
            target_drive = app.optionmenu_drive_var.get() + ":"  # z.B. D:\
            target_folder = folder_path[folder_drive.index(app.optionmenu_drive_var.get())]


        print("target drive: " + target_drive)
        print(f"Target folder {target_folder}")
        free_space = shutil.disk_usage(target_drive)[2]  # freier Speicherplatz auf Laufwerk
        if free_space < game_size:
            app.label_status_output["text"] = "Not enough drive space, choose different drive."
            app.update()
        else:

            app.label_status_output["text"] = "Drive space OK, starting to unzip."
            print("Drive space OK, starting to unzip.")
            app.update()
            append_to_config(setup_config_file, "location", target_folder)
            unzip()

def alt_game_dir():
    global target_folder
    global target_drive
    global game_name
    global alt_game_path


    # Um Spielordner zu backuppen, die nicht in den Standardordnern von GOG instaliert sind, oder wenn es sich nicht um GOG Spiele handelt
    target_folder = filedialog.askdirectory()
    if not target_folder == '':
        target_drive = target_folder[:3]
        app.optionmenu_drive.config(state=tk.DISABLED)  # Disables the dropdown menu to avoid double game selection
        alt_game_path = True
        app.label_status_output["text"] = target_folder
        app.update()
    return

def reset():
    # Reset the selected installation folder or path
    global folder_drive
    global alt_game_path
    global target_folder
    global target_drive

    app.optionmenu_drive_var.set(folder_drive[0])
    app.update()

    alt_game_path = False  # For alternative game path or non-GOG games
    target_drive = ''
    target_folder = ''
    app.label_status_output["text"] = "Choose target drive or custom folder."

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

#################################################################################

# Begin of UI

class ToolTip:
    # Designed with https://visualtkinter.com
    """Small hover tooltip. tkinter has no built-in one."""

    def __init__(self, widget, text, delay=500):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tip = None
        self._job = None
        # add="+" so this never replaces bindings the widget already has.
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _event=None):
        self._cancel()
        self._job = self.widget.after(self.delay, self._show)

    def _cancel(self):
        if self._job is not None:
            self.widget.after_cancel(self._job)
            self._job = None

    def _show(self):
        if self.tip is not None:
            return
        x = self.widget.winfo_rootx() + 12
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.tip = tk.Toplevel(self.widget)
        # No title bar or border — it should look like a tooltip, not a window.
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        tk.Label(
            self.tip,
            text=self.text,
            justify="left",
            background="#ffffff",
            relief="solid",
            borderwidth=1,
            padx=6,
            pady=3,
        ).pack()

    def _hide(self, _event=None):
        self._cancel()
        if self.tip is not None:
            self.tip.destroy()
            self.tip = None


class setup(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Setup")
        self.geometry("230x150")

        self.label = tk.Label(self, text=f"Setup for \n {game_name}")
        self.label.place(x=15, y=15, width=200, height=90)

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=67, y=100, width=96, height=32)

    def on_button_start(self):
        check_start()

class cleanup(tk.Tk):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Cleanup")
        self.geometry("230x150")

        self.label = tk.Label(self, text="Cleaning up temporary files..")
        self.label.place(x=15, y=15, width=200, height=90)

        self.button_start = tk.Button(self, text="Close", command=abort, state=tk.DISABLED)
        ToolTip(self.button_start, "Close programm and close drive tray.")
        self.button_start.place(x=67, y=100, width=96, height=32)

        # 2. Pass the reference to an external function (e.g., after 3 seconds)
        self.after(3000, lambda: cleanup_temp())

class first_disk(tk.Tk):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x500")

        self.optionmenu_drive_var = tk.StringVar()
        self.optionmenu_drive_var.set(folder_drive[0])

        self.label1 = tk.Label(self, text="Location")
        self.label1.place(x=0, y=296, width=100, height=30)

        self.optionmenu_drive = tk.OptionMenu(self, self.optionmenu_drive_var, *folder_drive)
        self.optionmenu_drive.place(x=100, y=296, width=135, height=28)
        ToolTip(self.optionmenu_drive, "Select standard GOG install paths.")

        self.button_search_folder = tk.Button(self, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=296, width=96, height=32)
        ToolTip(self.button_search_folder, "Select custom installation path.")

        self.label3 = tk.Label(self, text="or")
        self.label3.place(x=244, y=296, width=40, height=30)

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=197, y=455, width=90, height=32)
        ToolTip(self.button_close, "End program.")

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=455, width=90, height=32)
        ToolTip(self.button_start, "Start installation.")

        # Kept on self, or Python garbage-collects it and the image goes blank.
        self.image1_image = ImageTk.PhotoImage(Image.open(os.path.join(script_folder, "image.png")).resize((370, 277)))
        self.image1 = tk.Label(self, image=self.image1_image)
        self.image1.place(x=20, y=10, width=370, height=277)

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=420, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Label", bg="#ffffff")
        self.label_status_output.place(x=100, y=420, width=285, height=30)

        self.button_reset = tk.Button(self, text="Reset", command=self.on_button_reset)
        self.button_reset.place(x=100, y=455, width=90, height=32)
        ToolTip(self.button_reset, "Reset custom game location.")

        ###########################################################################
        # Progress bars
        ###########################################################################
        self.label9 = tk.Label(self, text="Zip progress")
        self.label9.place(x=0, y=335, width=90, height=26)
        self.zip_progress = tk.IntVar()
        self.progressbar_zip = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                               variable=self.zip_progress)
        self.progressbar_zip.place(x=100, y=335, width=285, height=20)

        self.label10 = tk.Label(self, text="Disc progress")
        self.label10.place(x=0, y=365, width=90, height=26)
        self.disc_progress = tk.IntVar()
        self.progressbar_disc = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.disc_progress)
        self.progressbar_disc.place(x=100, y=365, width=285, height=20)

        self.label11 = tk.Label(self, text="Game progress")
        self.label11.place(x=0, y=395, width=90, height=26)
        self.game_progress = tk.IntVar()
        self.progressbar_game = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.game_progress)
        self.progressbar_game.place(x=100, y=395, width=285, height=20)



    def on_button_search_folder(self):
        alt_game_dir()

    def on_button_close(self):
        abort()

    def on_button_start(self):
        check_drive()

    def on_button_reset(self):
        reset()

class second_disk(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x455")
        self.update_idletasks()

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=182, y=415, width=96, height=32)

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=415, width=96, height=32)

        # Kept on self, or Python garbage-collects it and the image goes blank.
        self.image1_image = ImageTk.PhotoImage(Image.open(os.path.join(script_folder, "image.png")).resize((370, 277)))
        self.image1 = tk.Label(self, image=self.image1_image)
        self.image1.place(x=20, y=10, width=370, height=277)

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=380, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Label", bg="#ffffff")
        self.label_status_output.place(x=100, y=380, width=290, height=30)

        ###########################################################################
        # Progress bars
        ###########################################################################
        self.label9 = tk.Label(self, text="Zip progress")
        self.label9.place(x=0, y=295, width=90, height=26)
        self.zip_progress = tk.IntVar()
        self.progressbar_zip = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                               variable=self.zip_progress)
        self.progressbar_zip.place(x=100, y=295, width=290, height=20)

        self.label10 = tk.Label(self, text="Disc progress")
        self.label10.place(x=0, y=325, width=90, height=26)
        self.disc_progress = tk.IntVar()
        self.progressbar_disc = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.disc_progress)
        self.progressbar_disc.place(x=100, y=325, width=290, height=20)

        self.label11 = tk.Label(self, text="Game progress")
        self.label11.place(x=0, y=355, width=90, height=26)
        self.game_progress = tk.IntVar()
        self.progressbar_game = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.game_progress)
        self.progressbar_game.place(x=100, y=355, width=290, height=20)



    def on_button_close(self):
        abort()

    def on_button_start(self):
        unzip()

class first_disk_no_image(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x230")

        self.optionmenu_drive_var = tk.StringVar()
        self.optionmenu_drive_var.set(folder_drive[0])

        self.label1 = tk.Label(self, text="Location")
        self.label1.place(x=0, y=25, width=100, height=30)

        self.optionmenu_drive = tk.OptionMenu(self, self.optionmenu_drive_var, *folder_drive)
        self.optionmenu_drive.place(x=100, y=25, width=135, height=28)
        ToolTip(self.optionmenu_drive, "Select standard GOG install paths.")

        self.button_search_folder = tk.Button(self, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=25, width=96, height=32)
        ToolTip(self.button_search_folder, "Select custom installation path.")

        self.label3 = tk.Label(self, text="or")
        self.label3.place(x=244, y=25, width=40, height=30)

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=197, y=185, width=90, height=32)
        ToolTip(self.button_close, "End program.")

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=185, width=90, height=32)
        ToolTip(self.button_start, "Start installation.")

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=145, width=80, height=30)

        self.label_status_output = tk.Label(self, text="label", bg="#ffffff")
        self.label_status_output.place(x=100, y=150, width=285, height=30)

        self.button_reset = tk.Button(self, text="Reset", command=self.on_button_reset)
        self.button_reset.place(x=100, y=185, width=90, height=32)
        ToolTip(self.button_reset, "Reset game location.")

        ###########################################################################
        # Progress bars
        ###########################################################################
        self.label9 = tk.Label(self, text="Zip progress")
        self.label9.place(x=0, y=65, width=90, height=26)
        self.zip_progress = tk.IntVar()
        self.progressbar_zip = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                               variable=self.zip_progress)
        self.progressbar_zip.place(x=100, y=65, width=285, height=20)

        self.label10 = tk.Label(self, text="Disc progress")
        self.label10.place(x=0, y=95, width=90, height=26)
        self.disc_progress = tk.IntVar()
        self.progressbar_disc = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.disc_progress)
        self.progressbar_disc.place(x=100, y=95, width=285, height=20)

        self.label11 = tk.Label(self, text="Game progress")
        self.label11.place(x=0, y=125, width=90, height=26)
        self.game_progress = tk.IntVar()
        self.progressbar_game = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.game_progress)
        self.progressbar_game.place(x=100, y=125, width=285, height=20)


    def on_button_search_folder(self):
        alt_game_dir()

    def on_button_close(self):
        abort()

    def on_button_start(self):
        check_drive()

    def on_button_reset(self):
        reset()

class second_disk_no_image(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x185")
        self.update_idletasks()

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=182, y=145, width=96, height=32)

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=145, width=96, height=32)

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=110, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Label", bg="#ffffff")
        self.label_status_output.place(x=100, y=110, width=290, height=30)

        ###########################################################################
        # Progress bars
        ###########################################################################
        self.label9 = tk.Label(self, text="Zip progress")
        self.label9.place(x=0, y=25, width=90, height=26)
        self.zip_progress = tk.IntVar()
        self.progressbar_zip = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                               variable=self.zip_progress)
        self.progressbar_zip.place(x=100, y=25, width=290, height=20)

        self.label10 = tk.Label(self, text="Disc progress")
        self.label10.place(x=0, y=55, width=90, height=26)
        self.disc_progress = tk.IntVar()
        self.progressbar_disc = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.disc_progress)
        self.progressbar_disc.place(x=100, y=55, width=290, height=20)

        self.label11 = tk.Label(self, text="Game progress")
        self.label11.place(x=0, y=85, width=90, height=26)
        self.game_progress = tk.IntVar()
        self.progressbar_game = ttk.Progressbar(self, orient="horizontal", mode="determinate",
                                                variable=self.game_progress)
        self.progressbar_game.place(x=100, y=85, width=290, height=20)



    def on_button_close(self):
        abort()

    def on_button_start(self):
        unzip()

#################################################################################
# Programm start
# define variables


# for unzipper

target_drive = ''
target_folder = ''
script_folder = os.getcwd()  # path where the setup and 7z.exe reside
print(script_folder)

src = "GOG Games"  # the both possible standard installation paths of GOG games
home_src = "Program Files (x86)\\GOG Galaxy\\Games"
alt_game_path = False
new_disc = True
running = True


##########################################################################


if __name__ == "__main__":

    arg = sys.argv
    print(arg)



    if len(arg) == 1 and new_disc == True:  # start the setup, that copies the script to temp and reruns it
        new_disc = False
        cwd_drive = os.getcwd()[0]  # drive letter of disc drive
        data_folder = "data"

        config_file = os.path.join(data_folder, "config.txt")
        config = read_config(config_file)

        game_name = argument_of(config, "game_name")
        disc_number = int(argument_of(config, "disc_number"))

        temp_dir = tempfile.gettempdir()
        # print(temp_dir)
        programm_folder = os.path.join(temp_dir, "Physical_Game_Maker_Installer")
        setup_config_file = "setup_config.txt"

        app = setup()

    elif len(arg) == 2 and arg[1] == "-u" and new_disc == True:  # start the unzipper


            # Read the configs that were created by setup.exe and the config from the disc
            setup_config_file = os.path.join(script_folder, "setup_config.txt")
            setup_config = read_config(setup_config_file)
            disc_drive = f"{argument_of(setup_config, "disc_drive")}:\\"  # drive letter of disc drive, where setup was started from

            data_folder = os.path.join(disc_drive, "data")  # where the compressed game data lies
            print(data_folder)
            config_file = os.path.join(data_folder, "config.txt")
            config = read_config(config_file)
            print(config)

            cover_image = cover_image_check(script_folder)
            game_name = argument_of(setup_config, "game_name")
            game_size = int(argument_of(config, "game_size"))
            game_size_part = int(argument_of(setup_config, "game_progress"))
            exe_path = argument_of(config, "exe_path")

            drives = get_drives()  # get the HDDs installed on the computer
            folder_drive, folder_path = get_targets(drives, src, home_src)
            print(folder_drive, folder_path)

            disc_number = int(argument_of(config, "disc_number"))
            if disc_number > 0:
                target_folder = argument_of(setup_config, "location")
                print(target_folder)




            if new_disc:
                print("starting")
                if cover_image:
                    if disc_number == 0:
                        app = first_disk()
                        app.label_status_output["text"] = "Choose target drive or custom folder."
                    else:
                        app = second_disk()
                        app.label_status_output["text"] = "Continue installation."

                else:
                    if disc_number == 0:
                        app = first_disk_no_image()
                        app.label_status_output["text"] = "Choose target drive or custom folder."
                    else:
                        app = second_disk_no_image()
                        app.label_status_output["text"] = "Continue installation."

                new_disc = False

    elif len(arg) == 2 and arg[1] == "-c":  # start the cleanup

        temp_dir = tempfile.gettempdir()
        script_folder = os.path.join(temp_dir, "Physical_Game_Maker_Installer")
        if os.path.isdir(script_folder):
            # Read the configs that were created by setup.exe and the config from the disc
            setup_config_file = os.path.join(script_folder, "setup_config.txt")
            setup_config = read_config(setup_config_file)
            disc_drive = f"{argument_of(setup_config, "disc_drive")}:\\"  # drive letter of disc drive, where setup was started from

            app = cleanup()

    app.mainloop()