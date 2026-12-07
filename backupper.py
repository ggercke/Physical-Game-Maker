# Physical Game Maker by ggercke
# version 0.9.2
# Original code self developed, now improved and expanded with help of ChatGPT and Google Gemini (help annotated in functions)
#

import ctypes
from ctypes import wintypes
import shutil
import subprocess
import os
import re
import sys

import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import stat

testburn = "NO" # YES / NO  - put to NO for production

#################################################
def get_drives():
    # Listet die im PC installierten Speicher- und optischen Laufwerke auf.
    # Mithilfe von ChatGPT am 17.10.2026, eigene Version war langsamer
    harddisk_drives = []
    optical_drives = []
    found_drives = ctypes.windll.kernel32.GetLogicalDrives()

    for i in range(26):
        if found_drives & (1 << i):
            drive = (chr(ord("A") + i))
            print(drive)
            drive_type = ctypes.windll.kernel32.GetDriveTypeW(f"{drive}:\\")
            if drive_type == 3:
                harddisk_drives.append(drive)
            elif drive_type == 5:
                optical_drives.append(drive)

    return harddisk_drives, optical_drives

def get_games(drives, src, home_src):
    # optimiert von ChatGPT am 17.10.2026, allerdings nur etwas schneller als mein eigener Code
    # Sucht installierte Spiele in den angegebenen Ordnern
    folders = []
    folder_path = []

    print("Getting installed games")

    for drive in drives:
        root = f"{drive}:\\"
        print(f"searching drive {root}")
        # Beide Verzeichnisse unabhängig prüfen
        for relative_path in (src, home_src):
            path = os.path.join(root, relative_path)

            try:
                with os.scandir(path) as entries:
                    for entry in entries:
                        try:
                            if entry.is_dir():
                                folders.append(entry.name)
                                folder_path.append(entry.path)
                        except OSError:
                            continue

            except OSError:
                # Laufwerk oder Verzeichnis nicht verfügbar
                continue

    print(f"Got {len(folders)} game folders")
    return folders, folder_path

def alt_game_dir():
    global source_folder
    global game_name
    global alt_game_path


    # Um Spielordner zu backuppen, die nicht in den Standardordnern von GOG instaliert sind, oder wenn es sich nicht um GOG Spiele handelt
    source_folder = filedialog.askdirectory()
    game_name = os.path.basename(source_folder)
    source_folder = os.path.dirname(source_folder)
    if len(source_folder) == 3:  # to catch the error of a folder like D:\game becoming D:\ instead of D:\
        source_folder = source_folder[:-1]
    if not source_folder == '':
        alt_game_path = True
        app.label_status_output["text"] = f"Selected game {game_name}"
        app.optionmenu_game.config(state=tk.DISABLED)  # Disables the dropdown menu to avoid double game selection
        app.update()
    print(source_folder)
    return

def select_cover_image():
    # To select a cover image that is shown during reinstallation
    # Used Google Gemini to quickly find an usable function and generate example code

    global cover_image


    cover_image_path = filedialog.askopenfilename(filetypes=(("Image files", ("*.png", "*.jpg")),("All Files", "*.*")))
    if f"{resource_folder}/image.png" in os.listdir(home_path): # clean up any residual image.png from previous runs
        os.remove(f"{resource_folder}/image.png")

    if cover_image_path:
        cover_image = True
        print(cover_image_path)
        filetype = os.path.splitext(cover_image_path)[1]
        print(filetype)
        shutil.copyfile(cover_image_path, os.path.join(home_path, resource_folder, f"image_raw{filetype}")) # copies and renames the file into image.jpg or image.png

        img = Image.open(os.path.join(home_path, resource_folder, f"image_raw{filetype}"))

        # Maximal height and width of th image, almost 4:3, but a few pixels wider, to better fit in
        max_image_size = (370, 277)

        # thumbnail() keeps the aspect ratio
        img.thumbnail(max_image_size, Image.Resampling.LANCZOS)
        # save the copied and resized image
        img.save(os.path.join(home_path, resource_folder, "image.png"))
        os.remove(os.path.join(home_path, resource_folder, f"image_raw{filetype}"))

        app.image1_image = ImageTk.PhotoImage(Image.open(os.path.join(home_path, resource_folder, "image.png")).resize((160, 120)))
        app.image1 = tk.Label(app, image=app.image1_image)
        app.image1.place(x=100, y=106, width=160, height=120)
        app.update()

def select_icon():
    # to select the disc icon of the installer discs
    # help from Google Gemini for the different icon sizes

    global custom_icon

    disc_icon_path = filedialog.askopenfilename(filetypes=(("Image files", ("*.png", "*.jpg", "*.ico")), ("All Files", "*.*")))
    if f"{resource_folder}/icon.ico" in os.listdir(home_path):  # clean up any residual icon.ico from previous runs
        os.remove(f"{resource_folder}/icon.ico")

    if disc_icon_path:
        custom_icon = True
        print(disc_icon_path)
        filetype = os.path.splitext(disc_icon_path)[1]
        print(filetype)
        shutil.copyfile(disc_icon_path, os.path.join(home_path, resource_folder,
                                                       f"icon_raw{filetype}"))  # copies and renames the file into image.jpg or image.png

        img = Image.open(os.path.join(home_path, resource_folder, f"icon_raw{filetype}")).convert("RGBA")

        icon_sizes = [
            (16, 16),
            (24, 24),
            (32, 32),
            (48, 48),
            (64, 64),
            (128, 128),
            (256, 256),
        ]

        # Maximal height and width of th image, almost 4:3, but a few pixels wider, to better fit in
        max_image_size = (96, 96)

        # thumbnail() keeps the aspect ratio
        img.thumbnail(max_image_size, Image.Resampling.LANCZOS)
        # save the copied and resized image
        img.save(os.path.join(home_path, resource_folder, "icon.ico"), format="ICO", sizes=icon_sizes)
        os.remove(os.path.join(home_path, resource_folder, f"icon_raw{filetype}"))

        app.image2_image = ImageTk.PhotoImage(
            Image.open(os.path.join(home_path, resource_folder, "icon.ico")).resize((96 ,96)))
        app.image2 = tk.Label(app, image=app.image2_image)
        app.image2.place(x=290, y=106, width=96, height=96)
        app.update()

def read_shortcut(shortcut_path):
    # written by ChatGPT
    command = f'''
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut("{shortcut_path}")
    $shortcut.TargetPath
    '''

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    target_path = result.stdout.strip()
    exe_name = os.path.basename(target_path)

    return target_path, exe_name

def search_game_exe(folder, game):
    # locates the name of the games exe file, that is linked in the "Launch game xy" link shortcut from GOG
    global game_exe
    global source_folder

    found_exe = False
    for file in os.listdir(os.path.join(folder, game)):
        #print(file)
        if "Launch" in file:
            game_exe = read_shortcut(os.path.join(folder, game, file))[1]
            found_exe = True
            break

    if not found_exe:
        process = game_exe_dialogue(app)
        app.wait_window(process)

    print(game_exe)




def check_3rd_party_tools(app_instance):
    # checks, if all the required tools are present in the resources folder
    global setup_space_programs

    files = os.listdir(os.path.join(home_path, resource_folder))
    #print(files)
    if not "7z.exe" in files or not "ImgBurn.exe" in files or not "PGMicon.ico" in files:
        app_instance.label_status_output.config(text="Required tool 7zip, Imageburn, setup or default icon missing.", bg="#fdcc0d")
        app_instance.button_start.config(state=tk.DISABLED)
        app_instance.button_reset.config(state=tk.DISABLED)
        app_instance.optionmenu_game.config(state=tk.DISABLED)
        app_instance.optionmenu_disks.config(state=tk.DISABLED)
        app_instance.optionmenu_ODD.config(state=tk.DISABLED)
        app_instance.optionmenu_temp.config(state=tk.DISABLED)
        app_instance.button_select_image.config(state=tk.DISABLED)
        app_instance.button_select_icon.config(state=tk.DISABLED)
        app_instance.button_close.config(bg="#fdcc0d")
        app_instance.update()
    else:
        print("Required 3rd party tools found!")
        setup_space_programs = os.path.getsize(os.path.join(home_path, resource_folder, "7z.exe")) + os.path.getsize(os.path.join(home_path, resource_folder, "setup.exe")) # space required for setup, 7zip, image.png and config

def check_drive():
    #
    # Überprüft, ob genug Speicherplatz für die gewählte Diskgröße bereitsteht und erfasst die Gesamtgröße des Spielordners
    #
    global temp_drive
    global temp_folder
    global config_file
    global zip_name
    global data_folder
    global home_path
    global games
    global disc_number
    global disc_size
    global files
    global sizes
    global large_files
    global large_file_sizes
    global source_folder
    global game_size
    global game_name
    global setup_space_programs
    global setup_space_images


    temp_drive = f"{app.optionmenu_TEMP_var.get()}:"
    app.optionmenu_temp.config(state=tk.DISABLED)
    temp_folder = os.path.join(temp_drive, "disc_temp")
    print("tempfolder", temp_folder)
    config_file = os.path.join(temp_folder, data_folder, "config.txt")
    zip_name = os.path.join(temp_folder, data_folder, "disc")


    if cover_image:
        setup_space_images += os.path.getsize(os.path.join(home_path, resource_folder, "image.png"))
    if custom_icon:
        setup_space_images += os.path.getsize(os.path.join(home_path, resource_folder, "icon.ico"))
    file_too_big = False

    #print(home_drive)
    if disc_number == 0:
        disc_size = disc_sizes[discs.index(app.optionmenu_disks_var.get())] - setup_space_programs - setup_space_images - setup_space
    else:
        disc_size = disc_sizes[discs.index(app.optionmenu_disks_var.get())] - setup_space -setup_space_images

    free_space = shutil.disk_usage(temp_drive)[2]  # free space on drive, important for temp folder

    if not alt_game_path:  # Read game directory from dropdown menu instead of folder selection dialogue
        source_folder = os.path.dirname(games[1][games[0].index(app.optionmenu_game_var.get())])
        print(source_folder)
        game_name = app.optionmenu_game_var.get()

    os.chdir(source_folder)  # Change working directory in game directory --- IMPORTANT!
    tree_folder = game_name

    search_game_exe(source_folder, game_name)  # if the games exe is not detected through the GOG shortcut, open a selection window


    if free_space > disc_size and disc_size != '':
        clear_temp(temp_folder, data_folder)

        files, sizes, error_files = scan_tree(tree_folder)
        print(f"error files {error_files}")
        if len(error_files) > 0:

            for i, file in enumerate(error_files):
                file_size = (test_compress(file,os.path.join(temp_folder, f"large_file_{i}"), disc_size))
                if file_size < disc_size:
                    large_files.append(f"{temp_folder}large_file_{i}")
                    large_file_sizes.append(file_size)
                    print("could compress large file")
                else:
                    print("One of the files is larger than selected disc size.")
                    reset("discs")
                    app.label_status_output["text"] = "One file is larger than selected disc size, try a bigger one. Resetting."
                    app.update()
                    file_too_big = True
                    break
        else:
            game_size = sum(sizes)
            if len(files) != 0 and not file_too_big:
                new_disc()
            elif file_too_big:  # remove zipped files, if still too big
                clear_temp(temp_folder, data_folder)
            else:
                app.label_status_output["text"] = "No files found"
                app.update()

    else:
        app.label_status_output["text"] = "Not enough free HDD space for temp folder of chosen disc size."
        app.optionmenu_temp.config(state=tk.ACTIVE)
        app.update()

def most_free_drive(drives):
    best_drive = ''
    best_drive_size = 0
    for drive in drives:
        free_space = shutil.disk_usage(f"{drive}:")[2]
        if free_space > best_drive_size:
            best_drive_size = free_space
            best_drive = drive

    return f"{best_drive}:"


def test_compress(file, zip_file, disc_size):
    zip_command = os.path.join(home_path, resource_folder, f'7z.exe a -t7z {zip_file}.7z "{file}"')  # 7zip is multithreaded :-)
    proc = subprocess.run(zip_command, shell=True, capture_output=True).stdout
    output = str(proc)
    # print(output)
    lines = output.split("\\n")
    print(lines)
    if "Everything is Ok" in output:  # zipping succesfull, never had an error, so I don't know the error codes
        size = os.path.getsize(f"{zip_file}.7z")
    else:
        print("zip_error")
        size = 0



    return size

#################################################
def abort():
    global temp_folder
    global data_folder
    global drive_letter
    global cover_image

    tray_control(drive_letter, "close")
    if os.path.isdir(temp_folder):  # only remove temp folder and not recreate it, like clear_temp() would do
        shutil.rmtree(temp_folder)
    # delete installer cover image and disc icon, if they exist
    if os.path.isfile(os.path.join(home_path, resource_folder, "image.png")):
        os.remove(os.path.join(home_path, resource_folder, "image.png"))
    if os.path.isfile(os.path.join(home_path, resource_folder, "icon.ico")):
        os.remove(os.path.join(home_path, resource_folder, "icon.ico"))

    app.quit()
    app.destroy()
    sys.exit(0)

def reset(scope):
    global drive_letter
    global disc_size
    global disc_name
    global disc_number
    global files
    global sizes
    global disc_full
    global game_name
    global game_size
    global alt_game_path
    global cover_image
    global temp_folder
    global data_folder
    global source_folder

    clear_temp(temp_folder, data_folder)

    if f"{resource_folder}/image.png" in os.listdir(home_path): # clean up any residual image.png from previous runs
        os.remove(f"{resource_folder}/image.png")
    if scope in ["all", "image"]:
        app.image1 = tk.Label(app, text="no_image_selected", width=160, height=120, bg="#ffffff")
        app.image1.place(x=100, y=106, width=160, height=120)
        app.image1 = tk.Label(app, text="no_icon_selected", width=96, height=96, bg="#ffffff")
        app.image1.place(x=290, y=106, width=96, height=96)
    if scope in ["all", "game"]:
        app.optionmenu_game_var.set("Select")
        app.label_status_output["text"] = "Choose game and disc size"
        app.optionmenu_game.config(state=tk.ACTIVE)
    if scope in ["all", "discs"]:
        app.optionmenu_disks_var.set(discs[0])
    if scope in ["all", "drive"]:
        app.optionmenu_ODD_var.set(ODD[0])


    app.update()

    drive_letter = ""
    disc_size = 0
    disc_name = ""
    disc_number = 0
    files = []
    sizes = []
    disc_full = False
    game_name = ""
    game_size = ""
    alt_game_path = False  # Für alternative Spielordner oder nicht GOG Spiele
    source_folder = ''
    cover_image = False

def zip_commandline(zip_list, zip_file, chunk_size):
    global game_size

    if os.path.isfile(os.path.join(home_path, resource_folder, "listfile.txt")):
        os.remove(os.path.join(home_path, resource_folder, "listfile.txt"))   # clear the old/non-existent file
    list_file = open(os.path.join(home_path, resource_folder, "listfile.txt"), "a")   # create a txt file with the file list to zip it with 7zip
    for file in zip_list:
        list_file.write(file + "\n")
    list_file.close()

    # reading of live progress from CLI done by Google Gemini
    exe_path = os.path.join(home_path, resource_folder, "7z.exe")
    listfile_path = os.path.join(home_path, resource_folder, "listfile.txt")

    command = [
        exe_path,
        "a",
        "-t7z",
        "-mx9",
        zip_file,
        f"@{listfile_path}",  # Keine extra Anführungszeichen nötig!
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
                        # flush=True erzwingt sofortige Anzeige in jeder IDE (VS Code, PyCharm etc.)
                        #print(f"Fortschritt: {percent}%", flush=True)

                        # Shows the realtime progress for this zipfile, the current disc and the whole game in total - by me
                        app.zip_progress.set(percent)
                        if not percent == 0:
                            app.progressbar_game.step(chunk_size / int(game_size))
                            app.progressbar_disc.step(chunk_size / int(disc_size) * 0.8837)  # don't know, how to predict compression. The float seems to bee a good estimate, if I compare the first zip file size with the disc size
                        app.update()

                        last_percent = percent
                buffer = ""

    return_code = process.wait()
    if return_code == 0:
        print("Fortschritt: 100% (Fertig!)", flush=True)
        size = os.path.getsize(zip_file)
        os.remove(os.path.join(home_path, resource_folder, "listfile.txt"))
    else:
        # Falls 7-Zip doch einen Fehler wirft, zeigen wir den Rest des Puffers an
        print(f"Fehler (Exit-Code {return_code}): {buffer}", flush=True)
        size = 0

    return size

def scan_tree (source_tree):
    global disc_size
    file_tree = []
    file_tree_size = []
    tree = source_tree
    file_or_folder = os.listdir(tree)
    error_files = []

    for file_or_folder_name in file_or_folder:
        if os.path.isdir(os.path.join(tree, file_or_folder_name)) == True:  # is the "file" a folder, then go down one level
            files, sizes, error_file = scan_tree(os.path.join(tree,file_or_folder_name))
            file_tree.extend(files)
            file_tree_size.extend(sizes)
            error_files.extend(error_file)
        elif os.path.isfile(os.path.join(tree, file_or_folder_name)) == True:  # 'file' is a file, then append to list, or erro list, if too large.
            if os.path.getsize(os.path.join(tree, file_or_folder_name)) > disc_size:
                error_files.append(os.path.join(tree, file_or_folder_name))
            else:
                file_tree.append(os.path.join(tree, file_or_folder_name))
                file_tree_size.append(os.path.getsize(os.path.join(tree, file_or_folder_name))) # read the files sizes >> optimizing the disc space

        else:
            print("file_or_folder_error")


    return file_tree, file_tree_size, error_files

def clear_temp(temp_folder, data_folder):
    if os.path.isdir(temp_folder):
        shutil.rmtree(temp_folder, onerror=onerror)
    os.mkdir(temp_folder)
    os.mkdir(os.path.join(temp_folder, data_folder))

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

def append_to_config(config_file,config_argument, config_value):
    file = open(config_file, "a")
    file.write(config_argument + ";" + str(config_value) + "\n")
    file.close()

def make_autorun():
    global game_name
    file = open(os.path.join(temp_folder, "autorun.inf"), "a")
    file.write("[AutoRun]\nopen=setup.exe\nicon=data\\icon.ico\nlabel=" + game_name)
    file.close()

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

#################################################
def build_list(files,sizes,disc_capacity): # zipt nur noch zu einer zipdatei, gibt zu zippende liste aus
    i_zip = len(files) - 1
    list_size = 0
    next_file_size = 0
    zip_list = []
    zip_number = 0
    list_full = 0


    while i_zip >= 0 and list_full == 0:
        file = files[i_zip]
        #print(i_zip,len(files))
        next_file_size = sizes[i_zip]

        if next_file_size != 0 and list_size + next_file_size >= disc_capacity:
            if list_size < disc_capacity:
                i_zip = i_zip - 1   # datei wird übersprungen, nächste testen
            else:
                list_full = 1
        else:                           # wenn noch Platz ist, hänge file an
            zip_list.append(file)
            list_size = list_size + next_file_size
            i = files.index(file)   # gezippte files aus der Liste entfernen >> für Optimierung wissen welche noch übrig sind
            del files[i]
            del sizes[i]
            i_zip = i_zip - 1   # auf zur nächsten Datei


    return (zip_list, list_size, files, sizes)

def zip_listed_tree( files, sizes, zip_name, disc_size, disc_number):
    # zips as many files as possible into the space of one disc, returns reduced file and file size list
    global disc_full
    global disc_percent
    zip_number = 0
    used_space = 0
    zip_number = 0
    uncompressed_size_of_disc = 0

    if len(large_files) > 0:  # if single large files are present, they are put onto the disc first, then the rest is filled up with compressed smaller ones. One per disc.
        print("inserting large file")
        for i, large_file in enumerate(large_files):
            if large_file_sizes[i] <= disc_size:
                used_space += large_file_sizes[i]  # mark the size of the file as used space
                shutil.move(large_file[i], temp_folder + data_folder) # move the file from the temp into the data folder, where the other files are compressed into
                del large_files[i]
                del large_file_sizes[i]

    while used_space <= disc_size and len(files) != 0 and min(sizes) <= disc_size - used_space:   # create progressional smaller zip files, to use the disc space optimally, zip size prediction is not possible reliably
        zip_list, list_size, files, sizes = build_list(files, sizes, disc_size - used_space)
        app.label_status_output["text"] = "zipping " + "disc" + str(disc_number) + "_" + str(zip_number) + ".7z"
        app.update()
        zipped_size = zip_commandline(zip_list, zip_name + str(disc_number) + "_" + str(zip_number) + ".7z", list_size)
        zip_number += 1

        disc_percent += int(zipped_size / int(disc_size) * 100)  # set to the real occupied disc space, since the step() during zipping cant predict the compression
        app.disc_progress.set(disc_percent)
        app.update()

        uncompressed_size_of_disc += disc_size - used_space  # total amount of game data, that is stored on this disc. Needed for progressbar in setup.
        used_space = used_space + zipped_size

    disc_full = True
    append_to_config(config_file, "disc_compressed_size", used_space)
    append_to_config(config_file, "game_size_part", uncompressed_size_of_disc)
    app.label_status_output["text"] = "disc full; used " + str(round(used_space/disc_size * 100)) + "%"
    app.update()
    return files, sizes, disc_number

def build_disc():
    # Packs alle the additional files to the disk and burns the disk via ImgBurns CLI interface.
    global disc_number
    global disc_size
    global disc_full
    global source_folder
    global drive_letter
    global disc_name
    global game_name

    disc_name = game_name
    app.button_start.configure(state=tk.DISABLED)  # so the process can't be messed up while running
    app.update()

    drive_letter = app.optionmenu_ODD_var.get()
    tray_control(drive_letter, "close")
    print(disc_number)
    if disc_number == 0:
        shutil.copy(os.path.join(home_path, resource_folder, "7z.exe"), os.path.join(temp_folder, data_folder))

    if cover_image:
        shutil.copy(os.path.join(home_path, resource_folder, "image.png"),os.path.join(temp_folder, data_folder, "image.png"))

    if custom_icon:
        shutil.copy(os.path.join(home_path, resource_folder, "icon.ico"),
                    os.path.join(temp_folder, data_folder))
    else:
        shutil.copy(os.path.join(home_path, resource_folder, "PGMicon.ico"), os.path.join(temp_folder, data_folder, "icon.ico"))

    burn_files = f"{os.path.join(home_path, resource_folder, "setup.exe")}|{os.path.join(temp_folder, "autorun.inf")}"
    burn_files += f"|{os.path.join(temp_folder, data_folder)}"
    print(burn_files)

    os.popen(rf"{os.path.join(home_path, resource_folder)}\\ImgBurn.exe /Mode BUILD /BUILDOUTPUTMODE DEVICE /TESTMODE " + testburn + " /SRC \"" + burn_files + "\" /DEST " + drive_letter + ": /VOLUMELABEL " + disc_name + " /SPEED MAX /EJECT YES /START /CLOSESUCCESS").read()
    disc_number = disc_number + 1  # if disc is full, burn it and head to the next one
    disc_full = False
    os.chdir(source_folder)  # change working directory into the target path in order to use direct path names (easier)
    app.button_start.configure(text="Continue", command=new_disc, state=tk.ACTIVE)
    app.button_close.configure(state=tk.ACTIVE)
    ToolTip(app.button_start,"Continue with packing and zipping the next disc.")
    app.update()

def new_disc():
    # Starts a new disc, zips the game folder and builds the autorun file.
    global files
    global sizes
    global disc_number
    global disc_percent
    global disc_size
    global disc_full
    global game_name
    global game_size
    global game_exe
    global drive_letter
    app.button_start.configure(state=tk.DISABLED)  # so the process can't be messed up while running, keep previous text
    app.button_close.configure(state=tk.DISABLED)
    app.button_reset.configure(state=tk.DISABLED)
    disc_percent = 0
    app.update()
    clear_temp(temp_folder, data_folder)

    append_to_config(config_file, "game_name", game_name)
    append_to_config(config_file, "game_size", game_size)
    append_to_config(config_file,"disc_number", disc_number)
    append_to_config(config_file, "exe_path", game_exe)

    make_autorun()
    #print(files)
    drive_letter = app.optionmenu_ODD_var.get()
    if len(files) != 0 and not disc_full:
        files, sizes, disc_number = zip_listed_tree(files, sizes, zip_name, disc_size, disc_number)
        app.disc_progress.set(100)
        app.update()
        tray_control(drive_letter, "open")
        #print(files)
        if len(files) == 0:
            append_to_config(config_file, "last_disc", 1)
        else:
            append_to_config(config_file, "last_disc", 0)

        app.button_start.configure(text="Burn disc", command=build_disc, state=tk.ACTIVE)  # so the process can't be messed up while running
        app.button_close.configure(state=tk.ACTIVE)
        ToolTip(app.button_start, "Close the drive tray and start ImgBurn.")
        app.update()

        #burn_window()  # open secondary window for burning process

    elif len(files) == 0:
        app.button_start.configure(state=tk.DISABLED)
        app.button_reset.configure(state=tk.DISABLED)
        app.label_status_output["text"] = "All files zipped and burnt :-)"
        app.button_close.configure(state=tk.ACTIVE, bg="#fdcc0d")
        app.update()

#########################################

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

class main_window(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Physical Game Maker")
        self.geometry("520x460")
        self.update_idletasks()
        self.geometry(
            f"+{(self.winfo_screenwidth() - 520) // 2}"
            f"+{(self.winfo_screenheight() - 380) // 2}"
        )
        self.protocol("WM_DELETE_WINDOW", self.close)  # Catches the "X" in the top right

        self.optionmenu_game_var = tk.StringVar()
        self.optionmenu_game_var.set("Select")
        self.optionmenu_disks_var = tk.StringVar()
        self.optionmenu_disks_var.set(discs[0])
        self.optionmenu_ODD_var = tk.StringVar()
        self.optionmenu_ODD_var.set(ODD[0])
        self.optionmenu_TEMP_var = tk.StringVar()
        self.optionmenu_TEMP_var.set(temp_drive[0])  # [0] to get rid of the :

        self.label1 = tk.Label(self, text="Select game")
        self.label1.place(x=0, y=30, width=100, height=30)

        self.optionmenu_game = tk.OptionMenu(self, self.optionmenu_game_var, "Select", *games[0])
        self.optionmenu_game.place(x=100, y=30, width=150, height=28)
        ToolTip(self.optionmenu_game, "Select game from standard GOG install paths.")

        self.label2 = tk.Label(self, text="Disc size")
        self.label2.place(x=0, y=68, width=80, height=30)

        self.button_search_folder = tk.Button(self, text="Search folder", command=self.on_button_search_folder)
        self.button_search_folder.place(x=290, y=28, width=96, height=30)
        ToolTip(self.button_search_folder, "Select custom install location.")

        self.label3 = tk.Label(self, text="or")
        self.label3.place(x=250, y=30, width=40, height=30)
        # Select optical disk size
        self.optionmenu_disks = tk.OptionMenu(self, self.optionmenu_disks_var,  *discs)
        self.optionmenu_disks.place(x=100, y=68, width=150, height=30)
        ToolTip(self.optionmenu_disks, "Select maximal capacity of optical media to use.")
        # Select optical disk drive
        self.optionmenu_ODD = tk.OptionMenu(self, self.optionmenu_ODD_var, *ODD)
        self.optionmenu_ODD.place(x=290, y=68, width=70, height=30)
        ToolTip(self.optionmenu_ODD, "Select disc drive to use.")

        self.label4 = tk.Label(self, text="drive")
        self.label4.place(x=250, y=68, width=40, height=30)

        self.label5 = tk.Label(self, text="Temp. drive")
        self.label5.place(x=0, y=413, width=80, height=30)

        self.optionmenu_temp = tk.OptionMenu(self, self.optionmenu_TEMP_var,  *HDD)
        self.optionmenu_temp.place(x=100, y=413, width=70, height=30)
        ToolTip(self.optionmenu_temp, "Select drive to store temporary files on.\nNeeds to be bigger than selected optical dic size.\nDrive with most free space already selected.")

        ###########################################################################
        #Buttons
        ###########################################################################
        # End program
        self.button_close = tk.Button(self, text="Close", command=self.on_button_close)
        self.button_close.place(x=300, y=413, width=96, height=30)
        ToolTip(self.button_close, "Closes programm and deletes all temporary files.")
        # Start file scan and packing
        self.button_start = tk.Button(self, text="Start", command=self.on_button_start)
        self.button_start.place(x=410, y=413, width=96, height=30)
        ToolTip(self.button_start, "Start packing of game and burn process.")

        self.button_reset = tk.Button(self, text="Reset", command=self.on_button_reset)
        self.button_reset.place(x=190, y=413, width=96, height=30)
        ToolTip(self.button_reset, "Reset custom game location and cover image.")

        if cover_image:
            self.image1_image = ImageTk.PhotoImage(Image.open("image_test.png").resize((160, 120)))
            self.image1 = tk.Label(self, image=self.image1_image)
        else:
            self.image1 = tk.Label(self, text="no_image_selected", width=160, height=120, bg="#ffffff")

        self.image1.place(x=100, y=106, width=160, height=120)

        self.button_select_image = tk.Button(self, text="Select image", command=self.on_button_select_image)
        self.button_select_image.place(x=100, y=236, width=96, height=30)
        ToolTip(self.button_select_image, "Select cover image or artwork \n to show during installation")

        self.label7 = tk.Label(self, text="Installer image")
        self.label7.place(x=10, y=106, width=90, height=26)

        if custom_icon:
            self.image2_image = ImageTk.PhotoImage(Image.open("image_test.png").resize((96, 96)))
            self.image2 = tk.Label(self, image=self.image1_image)
        else:
            self.image2 = tk.Label(self, text="no_icon_selected", width=160, height=120, bg="#ffffff")

        self.image2.place(x=290, y=106, width=96, height=96)

        self.button_select_image = tk.Button(self, text="Select image", command=self.on_button_select_image)
        self.button_select_image.place(x=100, y=236, width=96, height=30)
        ToolTip(self.button_select_image, "Select cover image or artwork \n to show during installation")

        self.button_select_icon = tk.Button(self, text="Select icon", command=self.on_button_select_icon)
        self.button_select_icon.place(x=290, y=236, width=96, height=30)
        ToolTip(self.button_select_icon, "Select disc icon of installation discs.")


        self.label8 = tk.Label(self, text="Status")
        self.label8.place(x=0, y=373, width=90, height=26)

        self.label_status_output = tk.Label(self, text="Choose game and disc size", bg="#ffffff")
        self.label_status_output.place(x=100, y=373, width=410, height=30)

        ###########################################################################
        #Progress bars
        ###########################################################################
        self.label9 = tk.Label(self, text="Zip progress")
        self.label9.place(x=0, y=290, width=90, height=26)
        self.zip_progress = tk.IntVar()
        self.progressbar_zip = ttk.Progressbar(self, orient="horizontal", mode="determinate", variable=self.zip_progress)
        self.progressbar_zip.place(x=100, y=290, width=410, height=20)

        self.label10 = tk.Label(self, text="Disc progress")
        self.label10.place(x=0, y=320, width=90, height=26)
        self.disc_progress = tk.IntVar()
        self.progressbar_disc = ttk.Progressbar(self, orient="horizontal", mode="determinate", variable=self.disc_progress)
        self.progressbar_disc.place(x=100, y=320, width=410, height=20)

        self.label11 = tk.Label(self, text="Game progress")
        self.label11.place(x=0, y=350, width=90, height=26)
        self.game_progress = tk.IntVar()
        self.progressbar_game = ttk.Progressbar(self, orient="horizontal", mode="determinate", variable=self.game_progress)
        self.progressbar_game.place(x=100, y=350, width=410, height=20)

        self.after(100, lambda:check_3rd_party_tools(self))  # Check if 7zip and Imageburn are present in script folder


    def on_button_search_folder(self):
        alt_game_dir()

    def on_button_close(self):
        abort()

    def on_button_start(self):
        check_drive()

    def on_button_reset(self):
        reset("all")

    def on_button_select_image(self):
        select_cover_image()

    def on_button_select_icon(self):
        select_icon()

    def close(self):
        self.quit()  # Beendet die Tkinter-mainloop() sofort
        self.destroy()  # Zerstört das Fenster und alle Widgets
        sys.exit(0)  # Beendet den Python-Interpreter sauber

class game_exe_dialogue(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Game Executable dialogue")
        self.geometry("520x120")

        # 1. Link to parent window (keeps it on top)
        self.transient(parent)

        # 2. Block all events to other windows
        self.grab_set()

        # Focus on the new window immediately
        self.focus_set()

        self.protocol("WM_DELETE_WINDOW", self.close)  # Catches the "X" in the top right

        self.label1 = tk.Label(self, text="The game's executable could not be identified automatically, please select:", wraplength=480)
        self.label1.place(x=20, y=20, width=480, height=30)

        self.button1 = tk.Button(self, text="Select", command=self.on_button1)
        self.button1.place(x=212, y=60, width=96, height=32)

    def on_button1(self):
        global game_exe
        game_exe = filedialog.askopenfilename(filetypes=(("Executable", ("*.exe")), ("All Files", "*.*")))
        game_exe = game_exe.split(source_folder)[1]

        #print(game_exe)
        self.destroy()

    def close(self):
        self.destroy()
#########################################
#cd = 700 * 1024 * 1024
#dvd = 4.38 * 1024 * 1024 *
#dvd-L = 8547991552
#bd = 25025314816

discs = ["CD (700MB)", "DVD (4.7GB)", "DVD-DL (8GB)", "BD (25GB)"]
disc_sizes = [700 * 1024 * 1024, 4700372992,  8547991552, 25025314816]

home_path = os.getcwd()
home_drive = home_path[0]
drive_letter = ""
disc_size = 0
disc_percent = 0
disc_name = ""
disc_number = 0
files = []
sizes = []
large_files = []  # for files that were too large, to fit on a whole disc uncompressed but do so if compressed
large_file_sizes = []
disc_full = False
game_name = ""
game_size = ""
game_exe = ""
alt_game_path = False  # For alternative game paths or non-GOG games
cover_image = False
custom_icon = False

src = "GOG Games"  # the both standard installation paths for GOG games
home_src = "Program Files (x86)\\GOG Galaxy\\Games"
source_folder = ''
resource_folder = "resources"

#check_3rd_party_tools()  # Check if 7zip and Imageburn are present in script folder

setup_space_programs = 0
setup_space_images = 0
setup_space = os.path.getsize(os.path.join(home_path, resource_folder, "setup.exe"))

print(setup_space_programs, setup_space)

HDD, ODD = get_drives()  # storage drives and optical drives, network drives excluded
# define temporary folders to store files that should be written to disc
temp_drive = most_free_drive(HDD)
temp_folder = os.path.join(temp_drive, "disc_temp")
data_folder = "data"
config_file = os.path.join(temp_folder, data_folder, "config.txt")
zip_name = os.path.join(temp_folder, data_folder, "disc")

# search for installed GOG games
games = get_games(HDD, src, home_src)

if source_folder == '':

    app = main_window()
    app.mainloop()



#####################################