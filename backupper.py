import shutil
import subprocess
import os
import tkinter as tk


testburn = "NO" # YES / NO

#################################################
letters = ['C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z']

dependencies = ["7z.exe","ImgBurn.exe","BurnDisk.exe","unzipper.exe"]

def check_dependencies():
    """
    Checks for the programm files, GDO needs to do it's work
    :return: check_state True/False
    """
    check_status = True
    local_files = os.listdir()
    for dep in dependencies:
        if dep not in local_files:
            check_status = False
            raise Exception(f"{dep} missing in programm folder, operation cannot continue without it. Ending programm.")
    return check_status
def get_drives(letters):
    drives = []
    print("getting drives...")
    for drive in letters:
        if os.path.isdir(drive + ':\\'):
            drives.append(drive)
    print("got drives")
    return drives

def get_games(drives, src, home_src):
    folders = []
    folder_path = []

    for drive in drives:
        path = os.path.join(drive + ":/",src)
        home_path = os.path.join(drive + ":/",home_src)
        if os.path.isdir(path):
            for folder in os.listdir(path):
                if os.path.isdir(os.path.join(path, folder)):
                    folders.append(folder)
                    folder_path.append((os.path.join(path, folder)))

        elif os.path.isdir(home_path):  # Spiele im Steamordner auf der Hauptfestplatte finden
            for folder in os.listdir(home_path):
                if os.path.isdir(os.path.join(home_path, folder)) and folder != "Steam Controller Configs" and folder != "Steamworks Shared":
                    folders.append(folder)
                    folder_path.append((os.path.join(home_path, folder)))
    return folders, folder_path

def check_drive():
    global home_drive
    global home_path
    global games
    global disc_number
    global disc_size
    global files
    global sizes
    global source_folder
    global game_size
    global game_name

    #print(home_drive)
    disc_size = disc_sizes[discs.index(clicked_disc.get())] - unzipper_space
    source_folder = games[1][games[0].index(clicked.get())][0] + ":/" + src
    free_space = shutil.disk_usage(home_drive+":")[2]  # freier Speicherplatz auf Laufwerk, wichtig für tem_disc Ordner
    os.chdir(source_folder)  # Working directory in das des Zielordners ändern, um direkten Pfad nutzen zu können
    if free_space > disc_size and disc_size != '':
        clear_temp(home_path + folder,data_folder)
        game_name = clicked.get()
        files, sizes = scan_tree(game_name)
        game_size = sum(sizes)
        if len(files) != 0:
          new_disc()
        else:
            output["text"] = "no files found"
            window.update()
    else:
        output["text"] = "not enough free hdd space for temp folder of chosen disc size"
        window.update()

def abort():
    global home_path
    global folder
    global data_folder
    clear_temp(home_path + folder,data_folder)
    window.destroy()    # schließt Programm und Fenster

#################################################
def zip_commandline(zip_list, zip_file):
    if os.path.isfile("listfile.txt"):
        os.remove("listfile.txt")   # clear the old/non existing file
    list_file = open("listfile.txt", "a")   # create a txt file with the file list to zip it with 7zip
    for file in zip_list:
        list_file.write(file + "\n")
    list_file.close()

    proc = subprocess.run(home_path + "\\7z.exe a -t7z " + zip_file + " @listfile.txt", capture_output=True).stdout # 7zip is multithreaded :-)
    output = str(proc)
    print(output)
    lines = output.split("\\n")
    print(lines)
    if "Everything is Ok" in output:    #zipping succesfull, never had an error, so I don't know the error codes
        size = os.path.getsize(zip_file)
        os.remove("listfile.txt")
    else:
        print("zip_error")
        size = 0
    return size

def scan_tree (src):
    file_tree = []
    file_tree_size = []
    tree = src
    file_or_folder = os.listdir(tree)

    for name in file_or_folder:
        #print(name)
        if os.path.isdir(os.path.join(tree, name)) == True:  # is the "file" a folder, then go down one level
            files, sizes = scan_tree(os.path.join(tree,name))
            file_tree.extend(files)
            file_tree_size.extend(sizes)
        elif os.path.isfile(os.path.join(tree, name)) == True:
            file_tree.append(os.path.join(tree,name))
            file_tree_size.append(os.path.getsize(os.path.join(tree,name))) # read the files sizes >> optimizing the disc space
        else :
            print("file_or_folder_error")

    return file_tree, file_tree_size

def clear_temp(folder, data_folder):    #folder = home_path + folder
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    os.mkdir(folder)
    os.mkdir(folder + data_folder)

def append_to_config(config_file,config_argument, config_value):
    global source_folder
    global home_path
    os.chdir(home_path + folder)
    file = open(config_file, "a")
    file.write(config_argument + " " + str(config_value) + "\n")
    file.close()
    os.chdir(source_folder)

def make_autorun():
    global source_folder
    global home_path
    os.chdir(home_path)
    file = open(home_path + folder + "/autorun.inf", "a")
    file.write("[AutoRun]\nopen=unzipper.exe\nicon=icon.ico\nlabel=" + clicked.get())
    file.close()
    os.chdir(source_folder)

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
    global disc_full
    zip_number = 0
    used_space = 0
    zip_number = 0
    while used_space <= disc_size and len(files) != 0 and min(sizes) <= disc_size - used_space:   # create progressional smaller zip files, to use the disc space optimally, zip size prediction is not possible
        zip_list, list_size, files, sizes = build_list(files, sizes, disc_size - used_space)
        output["text"] = "zipping " + zip_name + str(disc_number) + "_" + str(zip_number) + ".7z"
        window.update()
        zipped_size = zip_commandline(zip_list, zip_name + str(disc_number) + "_" + str(zip_number) + ".7z")
        zip_number = zip_number + 1
        used_space = used_space + zipped_size
    disc_full = True
    output["text"] = "disc full; used " + str(used_space) + " of " + str(disc_size)
    window.update()
    return files, sizes, disc_number

#########################################
def build_disc():
    global disc_number
    global disc_size
    global disc_full
    global source_folder
    global drive_letter
    global disc_name
    global game_name

    disc_name = game_name
    start_button.configure(text="Close tray and burn", command='')  # so the process can't be messed up while running
    window.update()

    os.chdir(home_path)
    drive_letter = clicked_drive.get()
    close_tray(drive_letter)

    b_files = "unzipper\\_internal|unzipper\\unzipper.exe|7z.exe"    # all single and additional files
    for file in os.listdir("disc_temp"):
        b_files += "|disc_temp\\" + file
    #print(b_files)

    os.popen("ImGBurn.exe /Mode BUILD /BUILDOUTPUTMODE DEVICE /TESTMODE " + testburn + " /SRC \"" + b_files + "\" /DEST " + drive_letter + ": /VOLUMELABEL " + disc_name + " /SPEED MAX /EJECT YES /START /CLOSESUCCESS").read()
    disc_number = disc_number + 1  # if disc is full, burn it and head to the next one
    disc_full = False
    os.chdir(source_folder)  # change working directory into the target path in order to use direct path names (easier)
    start_button.configure(text="Continue", command=new_disc)
    window.update()
def eject(drive_letter):
    return os.popen("burndisk.exe /eject " + drive_letter + ":").read()
def close_tray(drive_letter):
    return os.popen("burndisk.exe /close " + drive_letter + ":").read()
#########################################

def new_disc():
    global files
    global sizes
    global disc_number
    global disc_size
    global disc_full
    global game_name
    global game_size
    start_button.configure(command='')  # so the process can't be messed up while running, keep previous text
    window.update()
    clear_temp(home_path + folder, data_folder)

    append_to_config(config_file, "game_name", game_name)
    append_to_config(config_file, "game_size", game_size)
    append_to_config(config_file,"disc_number", disc_number)

    make_autorun()
    #print(files)
    drive_letter = clicked_drive.get()
    if len(files) != 0 and disc_full == False:
        files, sizes, disc_number = zip_listed_tree(files, sizes, zip_name, disc_size, disc_number)
        os.chdir(home_path)
        eject(drive_letter)
        if len(files) == 0:
            append_to_config(config_file,"last_disc", 1)
        else:
            append_to_config(config_file,"last_disc", 0)
        start_button.configure(text="Close tray and burn", command=build_disc)  # insert new disc
        window.update()
    elif len(files) == 0:
        start_button.configure(text="End program", command=abort)
        output["text"] = "All files zipped and burnt :-)"
#########################################









#########################################
#cd = 700 * 1024 * 1024
#dvd = 4.38 * 1024 * 1024 * 1024
#bd = 25 * 1024 * 1024 * 1024

discs = ['CD (700MB)',"DVD (4.7GB)","DVD-DL (8GB)","BD (25GB)"]
disc_sizes = [700 * 1024 * 1024,4.38 * 1024 * 1024 * 1024, 8547991552, 25025314816]

unzipper_space = 29000000   # space required for unzipper ca. 29MiB

home_path = os.getcwd()
home_drive = home_path[0]
folder = "\\disc_temp"
data_folder = "\\data"
config_file = "config.txt"
zip_name = home_path + folder + data_folder + "/disc"
drive_letter = ""
disc_size = 0
disc_name = ""
disc_number = 0
files = []
sizes = []
disc_full = False
game_name = ""
game_size = ""


src = "SteamLibrary/steamapps/common/"  # die beiden Möglichkeiten, wo Steamspiele installiert sein können
home_src = "Program Files (x86)/Steam/steamapps/common/"
source_folder = ''

def main():
    drives = get_drives(letters)
    print(drives)
    games = get_games(drives, src, home_src)
    disc_drive_options = letters[len(drives):]


    window = tk.Tk()
    label = tk.Label(text="disc backupper")

    window.rowconfigure(4, minsize=50, weight=1)
    window.columnconfigure(0, minsize=50, weight=1) # [0,1,2]

    if src != '':
        clicked = tk.StringVar()
        clicked.set("Steam game")
        open_button = tk.OptionMenu(window, clicked, *games[0])

        clicked_disc = tk.StringVar()
        clicked_disc.set("Disc size")
        disc_button = tk.OptionMenu(window, clicked_disc, *discs)

        clicked_drive = tk.StringVar()
        clicked_drive.set("Disc drive")
        drive_button = tk.OptionMenu(window, clicked_drive, *disc_drive_options)

        start_button = tk.Button(master=window, text="START", command=check_drive)
        output = tk.Label(master=window, text="Choose game and disc size")



    # Elemente im Grid anordnen
    open_button.grid(row=0, column=0)
    disc_button.grid(row=1, column=0)
    drive_button.grid(row=2, column=0)
    start_button.grid(row=3, column=0)
    output.grid(row=4, column=0)

    window.mainloop()
#####################################

if check_dependencies() == True:
    main()