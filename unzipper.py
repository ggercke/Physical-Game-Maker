import ctypes
from ctypes import wintypes
import os
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import shutil
import subprocess
import psutil
from tkinter import ttk
import tempfile
import sys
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
        path = os.path.join(drive + ":\\", src)
        home_path = os.path.join(drive + ":\\", home_src)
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
    config = read_config(config_file)

    print(disc_number)
    if int(argument_of(config, "disc_number")) == disc_number + 1 and not new_disc:
        print("found next disc")
        disc_number += 1
        delete_from_config(setup_config_file, "disc_number")
        append_to_config(setup_config_file, "disc_number", disc_number)
        unzip()
    else:
        print("wrong disc")



def next_disc_dialogue():
    global disc_number
    app.label_status_output["text"] = f"Please insert disc numer {disc_number + 1} and press OK"
    app.button_start.config(text="OK", command=next_disc)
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
    app.destroy()  # schließt Programm und Fenster
    running = False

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

def unzip():

    # Unzip the split and compressed zip files in /data to the chosen location
    global disc_number
    global target_folder
    global game_name



    app.label_status_output["text"] = "Preparing to unzip..."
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
                    app.label_status_output["text"] = "Unzipping " + str(i) + "/" + str(n-3)
                else:
                    app.label_status_output["text"] = "Unzipping " + str(i) + "/" + str(n-1)
                app.update()
                #print("Unzipping " + os.path.join(data_folder, file))
                zip_command = [rf"{script_folder}\\7z.exe", "x", rf"{os.path.join(data_folder, file)}", f"-o{target_folder}", "-y"]
                proc = subprocess.run(zip_command,shell=True, capture_output=True).stdout  # 7zip is multithreaded :-)
                console = str(proc)
                #print(console)
                lines = console.split("\\n")
                print(lines)
                if "Everything is Ok"  in console: # unzipping succesfull, never had an error, so I don't know the error codes
                    print("unzip succesfull")


        if argument_of(config, "last_disc") == "1":
            tray_control(disc_drive, "open")
            app.label_status_output["text"] = "All files extracted."
            os.remove(os.path.join(script_folder, setup_config_file))
            app.update()

        else:
            tray_control(disc_drive, "open")
            disc_number = int(argument_of(config, "disc_number"))
            next_disc_dialogue()

def check_drive():
    global target_drive
    global target_folder
    global game_name

    if not alt_game_path:
        target_drive = app.optionmenu_drive_var.get() + ":\\"  # z.B. D:\
        target_folder = folder_path[folder_drive.index(app.optionmenu_drive_var.get())]


    print("target drive: " + target_drive)
    print(f"Target folder {target_folder}")
    free_space = shutil.disk_usage(target_drive)[2]  # freier Speicherplatz auf Laufwerk
    if free_space < int(argument_of(config, "game_size")):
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

    alt_game_path = False  # Für alternative Spielordner oder nicht GOG Spiele
    target_drive = ''
    target_folder = ''
    app.label_status_output["text"] = "Choose target drive or custom folder."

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

class first_disk(tk.Tk):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x420")

        self.optionmenu_drive_var = tk.StringVar()
        self.optionmenu_drive_var.set(folder_drive[0])

        self.label1 = tk.Label(self, text="Location")
        self.label1.place(x=0, y=296, width=100, height=30)

        self.optionmenu_drive = tk.OptionMenu(self, self.optionmenu_drive_var, *folder_drive)
        self.optionmenu_drive.place(x=85, y=296, width=150, height=28)
        ToolTip(self.optionmenu_drive, "Select standard GOG install paths.")

        self.button_search_folder = tk.Button(self, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=296, width=96, height=32)
        ToolTip(self.button_search_folder, "Select custom installation path.")

        self.label3 = tk.Label(self, text="or")
        self.label3.place(x=244, y=296, width=40, height=30)

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=190, y=375, width=96, height=32)
        ToolTip(self.button_close, "End program.")

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=375, width=96, height=32)
        ToolTip(self.button_start, "Start installation.")

        # Kept on self, or Python garbage-collects it and the image goes blank.
        self.image1_image = ImageTk.PhotoImage(Image.open(script_folder + "\\image.png").resize((370, 277)))
        self.image1 = tk.Label(self, image=self.image1_image)
        self.image1.place(x=20, y=10, width=370, height=277)

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=330, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Label", bg="#ffffff")
        self.label_status_output.place(x=85, y=335, width=300, height=30)

        self.button_reset = tk.Button(self, text="Reset", command=self.on_button_reset)
        self.button_reset.place(x=85, y=375, width=96, height=32)
        ToolTip(self.button_reset, "Reset custom game location.")

    def on_button_search_folder(self):
        alt_game_dir()

    def on_button_close(self):
        abort()

    def on_button_start(self):
        check_drive()

    def on_button_reset(self):
        pass


class second_disk(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x375")
        self.update_idletasks()
        self.geometry(
            f"+{(self.winfo_screenwidth() - 410) // 2}"
            f"+{(self.winfo_screenheight() - 420) // 2}"
        )

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=182, y=330, width=96, height=32)

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=330, width=96, height=32)

        # Kept on self, or Python garbage-collects it and the image goes blank.
        self.image1_image = ImageTk.PhotoImage(Image.open(script_folder + "\\image.png").resize((370, 277)))
        self.image1 = tk.Label(self, image=self.image1_image)
        self.image1.place(x=20, y=10, width=370, height=277)

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=296, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Label", bg="#ffffff")
        self.label_status_output.place(x=70, y=296, width=320, height=30)

    def on_button_close(self):
        abort()

    def on_button_start(self):
        unzip()


class first_disk_no_image(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title(f"{game_name} installer")
        self.geometry("410x150")

        self.optionmenu_drive_var = tk.StringVar()
        self.optionmenu_drive_var.set(folder_drive[0])

        self.label1 = tk.Label(self, text="Location")
        self.label1.place(x=0, y=25, width=100, height=30)

        self.optionmenu_drive = tk.OptionMenu(self, self.optionmenu_drive_var, *folder_drive)
        self.optionmenu_drive.place(x=85, y=25, width=150, height=28)
        ToolTip(self.optionmenu_drive, "Select standard GOG install paths.")

        self.button_search_folder = tk.Button(self, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=25, width=96, height=32)
        ToolTip(self.button_search_folder, "Select custom installation path.")

        self.label3 = tk.Label(self, text="or")
        self.label3.place(x=244, y=25, width=40, height=30)

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=190, y=105, width=96, height=32)
        ToolTip(self.button_close, "End program.")

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=105, width=96, height=32)
        ToolTip(self.button_start, "Start installation.")

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=65, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Choose GOG drive or custom path for installation.", bg="#ffffff")
        self.label_status_output.place(x=85, y=65, width=300, height=30)

        self.button_reset = tk.Button(self, text="Reset", command=self.on_button_reset)
        self.button_reset.place(x=85, y=105, width=96, height=32)
        ToolTip(self.button_reset, "Reset game location.")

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
        self.geometry("410x105")
        self.update_idletasks()
        self.geometry(
            f"+{(self.winfo_screenwidth() - 410) // 2}"
            f"+{(self.winfo_screenheight() - 105) // 2}"
        )

        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=182, y=65, width=96, height=32)

        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=65, width=96, height=32)

        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=25, width=80, height=30)

        self.label_status_output = tk.Label(self, text="Label", bg="#ffffff")
        self.label_status_output.place(x=70, y=25, width=320, height=30)

    def on_button_close(self):
        abort()

    def on_button_start(self):
        unzip()

"""
class next_disc_dialogue(tk.Toplevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Next Disc")
        self.geometry("230x120")


        self.label = tk.Label(self, text=f"Please insert disc numer {disc_number + 1} and press OK")
        self.label.place(x=15, y=15, width=200, height=90)


        self.button_start = tk.Button(self, text="OK", command=self.on_button_start)
        self.button_start.place(x=67, y=70, width=96, height=32)

    def on_button_start(self):
        new_disc = next_disc()
        if new_disc:
            self.destroy()
"""
#################################################################################
# Programm start
# define variables
os.chdir(r"C:\Users\Gerri\AppData\Local\Temp\Physical_Game_Maker_Installer") ####### nur zum testen

target_drive = ''
target_folder = ''
script_folder = os.getcwd()  # path where the unzipper and 7z.exe reside

src = "GOG Games"  # the both possible standard installation paths of GOG games
home_src = "Program Files (x86)\\GOG Galaxy\\Games"
alt_game_path = False
new_disc = True
running = True

# Read the configs that were created by setup.exe and the config from the disc
setup_config_file = "setup_config.txt"
setup_config = read_config(setup_config_file)

disc_drive = argument_of(setup_config, "disc_drive")  # drive letter of disc drive, where setup was started from

data_folder = disc_drive + ":\\data"  # where the compressed game data lies
config_file = data_folder + "\\config.txt"
config = read_config(config_file)
print(config)




cover_image = cover_image_check(script_folder)
game_name = argument_of(setup_config,"game_name")

drives = get_drives()  # get the HDDs installed on the computer
folder_drive, folder_path = get_targets(drives, src, home_src)
print(folder_path)

disc_number = int(argument_of(config, "disc_number"))
if disc_number > 0:
    target_folder = argument_of(setup_config, "location")
    print(target_folder)
##########################################################################


if __name__ == "__main__":

    while running:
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
            app.mainloop()