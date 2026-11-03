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


def get_tragets(drives, src, home_src):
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


def search_marker():
    global target_folder
    global game_name

    if os.path.exists(os.path.join(temp_dir, "Game_Disc_Backupper_installer.txt")):
        content = read_config(os.path.join(temp_dir, "Game_Disc_Backupper_installer.txt"))
        if argument_of(content, "game_name") == game_name:
            target_folder = argument_of(content, "target_folder")
            print("Found target folder for current game")
            return True

    else:
        return False

""" usable, if python script stayed alive over a disc change
def next_disc():
    global disc_number
    read_config(config_file)
    new_disc_number = argument_of(config_file, "disc_number")

    if new_disc_number == disc_number:
        output["text"] = "Insert disc number " + str(disc_number + 1) + " then press OK"
        window.update()
    elif new_disc_number == disc_number + 1:
        disc_number = new_disc_number
        output["text"] = "Disc number " + str(disc_number) + " loaded."
        start_button.configure(text="unzip", command=unzip)
        window.update()
    else:
        output["text"] = "Insert disc number " + str(disc_number + 1) + " then press OK\nThis is disc number " + str(new_disc_number)
        window.update()
"""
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

def cover_image_check(data_folder):
    return "image.png" in os.listdir(data_folder)

def abort():
    app.root.destroy()  # schließt Programm und Fenster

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
    app.root.update()

    #print(os.path.join(target_path,argument_of(config,"game_name")))
    if os.path.isdir(os.path.join(target_folder, game_name)) and argument_of(config,"disc_number") == "0":  # wenn Ordner noch da ist, abbrechen
        app.label_status_output["text"] = target_folder + game_name + " is still existent on this drive. Please remove or end application."
        app.root.update()
    else:
        files = os.listdir(data_folder)
        print(files)
        i = 0
        n = len(files)
        for file in files:
            if ".7z" in file:  # To prevent error on e.g. image.png
                i+= 1
                app.label_status_output["text"] = "Unzipping " + str(i) + "/" + str(n)
                app.root.update()
                #print("Unzipping " + os.path.join(data_folder, file))
                zip_command = [r"7z.exe", "x", rf"{os.path.join(data_folder, file)}", f"-o{target_folder}", "-y"]
                proc = subprocess.run(zip_command,shell=True, capture_output=True).stdout  # 7zip is multithreaded :-)
                console = str(proc)
                #print(console)
                #lines = console.split("\\n")
                #print(lines)
                if "Everything is Ok"  in console: # unzipping succesfull, never had an error, so I don't know the error codes
                    print("unzip succesfull")


        if argument_of(config, "last_disc") == "1":
            tray_control(cwd_drive, "open")
            app.label_status_output["text"] = "All files extracted, eject disc manually."
            os.remove(os.path.join(temp_dir, "Game_Disc_Backupper_installer.txt"))
            app.root.update()

        else:
            tray_control(cwd_drive, "open")
            disc_number = int(argument_of(config, "disc_number"))
            app.label_status_output["text"] = "Insert disc number " + str(disc_number + 1) + ". Press OK to end this disc"
            app.button_start.configure(state=tk.DISABLED)    # =next_disc
            app.root.update()


def check_drive():
    global target_drive
    global target_folder
    global game_name

    if not alt_game_path:
        target_drive = app.optionmenu_drive_var.get() + ":\\"  # z.B. D:\
        target_folder = folder_path[folder_drive.index(app.optionmenu_drive_var.get())]
        #print(f"Target folder {target_folder}")

    print("target drive: " + target_drive)
    free_space = shutil.disk_usage(target_drive)[2]  # freier Speicherplatz auf Laufwerk
    if free_space < int(argument_of(config, "game_size")):
        app.label_status_output["text"] = "Not enough drive space, choose different drive."
        app.root.update()
    else:

        marker_file = open(os.path.join(temp_dir, "Game_Disc_Backupper_installer.txt"), "w")
        marker_file.write("target_folder;" + target_folder + "\n" +  "game_name;" + game_name )  # Schreiben Sie einfach den Laufwerksbuchstaben hinein!
        marker_file.close()

        app.label_status_output["text"] = "Drive space OK, starting to unzip."
        print("Drive space OK, starting to unzip.")
        app.root.update()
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
        app.root.update()
    return



def chek_for_launcher():
    # to detect, if Steam is running. Steam needs to be restarted, to detect reinstalled game
    return "steamwebhelper.exe" in (p.name() for p in psutil.process_iter())

#################################################################################
#################################################################################
# Programm start
# define variables

"""def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    # Startet das Skript neu mit Admin-Rechten
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
    sys.exit() # Beendet die aktuelle Instanz ohne Admin-Rechte
"""
target_drive = ''
target_folder = ''
config_file = "config.txt"
config = read_config(config_file)

cwd_drive = os.getcwd()[0] # drive letter of disc drive
data_folder = "data"
src = "GOG Games"  # die beiden Möglichkeiten, wo GOG-Spiele installiert sein können
home_src = "Program Files (x86)\GOG Galaxy\Games"
alt_game_path = False
cover_image = cover_image_check(data_folder)
game_name = argument_of(config,"game_name")

temp_dir = tempfile.gettempdir()
print(f"temp dir {temp_dir}")







drives = get_drives()
folder_drive, folder_path = get_tragets(drives, src, home_src)
print(folder_path)
found_marker = search_marker()

disc_number = 0

if argument_of(config, "disc_number") != "0" and found_marker:
    target_drive = target_folder[:3]


##########################################################################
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

class first_disk:

    def __init__(self, root):
        self.root = root
        root.title(f"{game_name} installer")
        root.geometry("410x420")

        self.optionmenu_drive_var = tk.StringVar()
        self.optionmenu_drive_var.set(folder_drive[0])

        self.label1 = tk.Label(root, text="Location")
        self.label1.place(x=0, y=296, width=100, height=30)

        self.optionmenu_drive = tk.OptionMenu(root, self.optionmenu_drive_var, *folder_drive)
        self.optionmenu_drive.place(x=85, y=296, width=150, height=28)
        ToolTip(self.optionmenu_drive, "Select standard GOG install paths.")

        self.button_search_folder = tk.Button(root, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=296, width=96, height=32)
        ToolTip(self.button_search_folder, "Select custom installation path.")

        self.label3 = tk.Label(root, text="or")
        self.label3.place(x=244, y=296, width=40, height=30)

        self.button_close = tk.Button(root, text="Close", command=self.on_button_close)
        self.button_close.place(x=190, y=375, width=96, height=32)
        ToolTip(self.button_close, "End program.")

        self.button_start = tk.Button(root, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=375, width=96, height=32)
        ToolTip(self.button_start, "Start installation.")

        # Kept on self, or Python garbage-collects it and the image goes blank.
        self.image1_image = ImageTk.PhotoImage(Image.open("data/image.png").resize((370, 277)))
        self.image1 = tk.Label(root, image=self.image1_image)
        self.image1.place(x=20, y=10, width=370, height=277)

        self.label8 = tk.Label(root, text="Status")
        self.label8.place(x=0, y=330, width=80, height=30)

        self.label_status_output = tk.Label(root, text="Label", bg="#ffffff")
        self.label_status_output.place(x=85, y=335, width=300, height=30)

        self.button_reset = tk.Button(root, text="Reset", command=self.on_button_reset)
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


class second_disk:
    def __init__(self, root):
        self.root = root
        root.title(f"{game_name} installer")
        root.geometry("410x375")
        root.update_idletasks()
        root.geometry(
            f"+{(root.winfo_screenwidth() - 410) // 2}"
            f"+{(root.winfo_screenheight() - 420) // 2}"
        )

        self.button_close = tk.Button(root, text="Close", command=self.on_button_close)
        self.button_close.place(x=182, y=330, width=96, height=32)

        self.button_start = tk.Button(root, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=330, width=96, height=32)

        # Kept on self, or Python garbage-collects it and the image goes blank.
        self.image1_image = ImageTk.PhotoImage(Image.open("data/image.png").resize((370, 277)))
        self.image1 = tk.Label(root, image=self.image1_image)
        self.image1.place(x=20, y=10, width=370, height=277)

        self.label8 = tk.Label(root, text="Status")
        self.label8.place(x=0, y=296, width=80, height=30)

        self.label_status_output = tk.Label(root, text="Label", bg="#ffffff")
        self.label_status_output.place(x=70, y=296, width=320, height=30)

    def on_button_close(self):
        abort()

    def on_button_start(self):
        unzip()


class first_disk_no_image:
    def __init__(self, root):
        self.root = root
        root.title(f"{game_name} installer")
        root.geometry("410x150")

        self.optionmenu_drive_var = tk.StringVar()
        self.optionmenu_drive_var.set(folder_drive[0])

        self.label1 = tk.Label(root, text="Location")
        self.label1.place(x=0, y=25, width=100, height=30)

        self.optionmenu_drive = tk.OptionMenu(root, self.optionmenu_drive_var, *folder_drive)
        self.optionmenu_drive.place(x=85, y=25, width=150, height=28)
        ToolTip(self.optionmenu_drive, "Select standard GOG install paths.")

        self.button_search_folder = tk.Button(root, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=25, width=96, height=32)
        ToolTip(self.button_search_folder, "Select custom installation path.")

        self.label3 = tk.Label(root, text="or")
        self.label3.place(x=244, y=25, width=40, height=30)

        self.button_close = tk.Button(root, text="Close", command=self.on_button_close)
        self.button_close.place(x=190, y=105, width=96, height=32)
        ToolTip(self.button_close, "End program.")

        self.button_start = tk.Button(root, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=105, width=96, height=32)
        ToolTip(self.button_start, "Start installation.")

        self.label8 = tk.Label(root, text="Status")
        self.label8.place(x=0, y=65, width=80, height=30)

        self.label_status_output = tk.Label(root, text="Label", bg="#ffffff")
        self.label_status_output.place(x=85, y=65, width=300, height=30)

        self.button_reset = tk.Button(root, text="Reset", command=self.on_button_reset)
        self.button_reset.place(x=85, y=105, width=96, height=32)
        ToolTip(self.button_reset, "Reset custom game location.")

    def on_button_search_folder(self):
        alt_game_dir()

    def on_button_close(self):
        abort()

    def on_button_start(self):
        check_drive()

    def on_button_reset(self):
        pass


class second_disk_no_image:
    def __init__(self, root):
        self.root = root
        root.title(f"{game_name} installer")
        root.geometry("410x105")
        root.update_idletasks()
        root.geometry(
            f"+{(root.winfo_screenwidth() - 410) // 2}"
            f"+{(root.winfo_screenheight() - 105) // 2}"
        )

        self.button_close = tk.Button(root, text="Close", command=self.on_button_close)
        self.button_close.place(x=182, y=65, width=96, height=32)

        self.button_start = tk.Button(root, text="Start", command=self.on_button_start)
        self.button_start.place(x=294, y=65, width=96, height=32)

        self.label8 = tk.Label(root, text="Status")
        self.label8.place(x=0, y=25, width=80, height=30)

        self.label_status_output = tk.Label(root, text="Label", bg="#ffffff")
        self.label_status_output.place(x=70, y=25, width=320, height=30)

    def on_button_close(self):
        abort()

    def on_button_start(self):
        unzip()

if __name__ == "__main__":
    root = tk.Tk()



    if cover_image:
        if argument_of(config, "disc_number") == "0":
            app = first_disk(root)
            app.label_status_output["text"] = "Choose target drive or custom folder."
        elif argument_of(config, "disc_number") != "0" and not found_marker:
            app = first_disk(root)
            app.label_status_output["text"] = "No install marker found, choose target drive manually."
        else:
            app = second_disk(root)
            app.label_status_output["text"] = "Target path " + target_folder + " found, start unzipping."

    else:
        if argument_of(config, "disc_number") == "0":
            app = first_disk_no_image(root)
            app.label_status_output["text"] = "Choose target drive or custom folder."
        elif argument_of(config, "disc_number") != "0" and not found_marker:
            app = first_disk_no_image(root)
            app.label_status_output["text"] = "No install marker found, choose target drive manually."
        else:
            app = second_disk_no_image(root)
            app.label_status_output["text"] = "Target path " + target_folder + " found, start unzipping."



    root.mainloop()