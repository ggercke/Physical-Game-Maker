import os
import tkinter as tk
import shutil
import subprocess
import psutil

def get_drives(letters):
    print("getting drives...")
    drives = []
    for drive in letters:
        if os.path.isdir(drive + ':\\'):
            drives.append(drive)
    print("got drives")
    return drives


def get_tragets(drives, src, home_src):
    folder_drives = []
    folder_path = []

    for drive in drives:
        path = os.path.join(drive + ":/", src)
        home_path = os.path.join(drive + ":/", home_src)
        if os.path.isdir(path):
            folder_drives.append(drive)
            folder_path.append(path)

        elif os.path.isdir(home_path):  # Spiele im Steamordner auf der Hauptfestplatte finden
            folder_drives.append(drive)
            folder_path.append(path)
    return folder_drives, folder_path


def search_marker(drives):
    print("searching marker")
    this_drive = ""
    for drive in drives:
        if os.path.exists(os.path.join(drive + ":", "unzipper_this_drive.txt")):
            this_drive = drive
            print("found marker on " + drive)
            break
        else:
            this_drive = ""
            print("found no marker on " + drive)
    return this_drive


def eject(drive_letter):
    return os.popen("burndisk.exe /eject " + drive_letter + ":").read()

"""
def next_disc():
    global disc_number
    read_config(config_file)
    new_disc_number = config_of(config_file, "disc_number")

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
        line_value = line.split(" ")
        print(line_value)
        if line_value[0] != '':
            config_arg.append(line_value[0])
            config_val.append(line_value[1])
    return config_arg, config_val


def config_of(config, argument):
    return config[1][config[0].index(argument)]


def abort():
    window.destroy()  # schließt Programm und Fenster


def unzip():
    global disc_number
    output["text"] = "Preparing to unzip..."
    window.update()
    target_path = folder_path[folder_drive.index(target_drive.split(":")[0])]
    #print(os.path.join(target_path,config_of(config,"game_name")))
    if os.path.isdir(os.path.join(target_path,config_of(config,"game_name"))) == True and config_of(config,"disc_number") == "0":  # wenn Ordner noch da ist, abbrechen
        output["text"] = target_path + " is still existent on this drive. Please remove or end application."
        start_button.configure(text="End program", command=abort)
        window.update()
    else:
        files = os.listdir(data_folder)
        #print(files)
        i = 0
        n= len(files)
        for file in files:
            i+=1
            output["text"]= "Unzipping " + str(i) + "/" + str(n)
            window.update()
            #print("Unzipping " + os.path.join(data_folder, file))
            proc = subprocess.run("7z.exe x " + os.path.join(data_folder, file) + " -o" + target_path + " -y", capture_output=True).stdout  # 7zip is multithreaded :-)
            console = str(proc)
            #print(console)
            lines = console.split("\\n")
            #print(lines)
            if "Everything is Ok"  in console: # unzipping succesfull, never had an error, so I don't know the error codes
                print("unzip succesfull")


        if config_of(config, "last_disc") == "1":
            #eject(cwd_drive)
            output["text"] = "All files extracted, eject disc manually."
            os.remove(os.path.join(target_drive + ":", "unzipper_this_drive.txt"))
            start_button.configure(text="End programm", command=abort)
            window.update()

        else:
            #eject(cwd_drive)
            disc_number = int(config_of(config, "disc_number"))
            output["text"] = "Insert disc number " + str(disc_number + 1) + ". Press OK to end this disc"
            start_button.configure(text="OK", command=abort)    # =next_disc
            window.update()


def check_drive():
    global target_drive
    target_drive = clicked.get() + ":/"  # z.B. D:/
    #print("target drive:" + target_drive)
    free_space = shutil.disk_usage(target_drive)[2]  # freier Speicherplatz auf Laufwerk
    if free_space < int(config_of(config, "game_size")):
        output["text"] = "Not enough drive space, choose different drive"
        start_button.configure(text="Check drive space", command=check_drive)
        window.update()
    else:
        marker_file = open(os.path.join(target_drive, "unzipper_this_drive.txt"), "w")  # Marker für nachfolgende Disks erstellen
        marker_file.write("Just to mark the target drive for following discs. Delete if not done so automatically.")
        marker_file.close()
        output["text"] = "Drive space OK"
        start_button.configure(text="unzip", command=unzip)
        window.update()


def chek_for_launcher():
    # to detect, if Steam is running. Steam needs to be restartet, to detect reinstalled game
    return "steamwebhelper.exe" in (p.name() for p in psutil.process_iter())

#################################################################################
#################################################################################
# Programm start
# define variables
letters = ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

target_drive = ""
config_file = "config.txt"
config = read_config(config_file)

cwd_drive = os.getcwd()[0]
data_folder = "data"
src = "SteamLibrary/steamapps/common/"  # die beiden Möglichkeiten, wo Steamspiele installiert sein können
home_src = "Program Files (x86)/Steam/steamapps/common/"

drives = get_drives(letters)
folder_drive, folder_path = get_tragets(drives, src, home_src)
marked_drive = search_marker(drives)

disc_number = 0

if config_of(config, "disc_number") != "0" and marked_drive != "":
    target_drive = marked_drive


##########################################################################
# Begin of UI

window = tk.Tk()
label = tk.Label(text="unzipper")

# Grid anlegen
window.rowconfigure(2, minsize=50, weight=1)
window.columnconfigure(0, minsize=50, weight=1)  # [0,1,2]

# Elemente anlegen
clicked = tk.StringVar()
clicked.set("wait")
open_button = tk.OptionMenu(window, clicked, *folder_drive)
start_button = tk.Button(master=window, text="wait")
output = tk.Label(master=window, text="wait")

if config_of(config, "disc_number") == "0":
    clicked = tk.StringVar()
    clicked.set("drive")
    open_button = tk.OptionMenu(window, clicked, *folder_drive)
    start_button = tk.Button(master=window, text="Check drive space", command=check_drive)
    output["text"] = "Choose target drive"
elif config_of(config, "disc_number") != "0" and marked_drive == "":
    clicked = tk.StringVar()
    clicked.set("Found drive")
    open_button = tk.OptionMenu(window, clicked, *folder_drive)
    start_button = tk.Button(master=window, text="unzip", command=unzip)
    output["text"] = "No marker found, choose target drive manually"
else:
    clicked = tk.StringVar()
    clicked.set(" Found drive")
    open_button = tk.OptionMenu(window, clicked, *folder_drive)
    start_button = tk.Button(master=window, text="unzip", command=unzip)
    output["text"] = "Target drive " + target_drive + " found, start unzipping"

# Elemente im Grid anordnen
open_button.grid(row=0, column=0)
start_button.grid(row=1, column=0)
output.grid(row=2, column=0)

window.mainloop()
