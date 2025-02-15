from __future__ import print_function
import subprocess
import os




def burn_disc(folder, drive_letter, disc_name): #kann nur ISOs
    return os.popen("ImGBurn.exe /Mode WRITE /SRC \"" + folder + "\" /DEST " + drive_letter + ": /VOLUMELABEL " + disc_name + " /SPEED MAX /EJECT YES /START /CLOSESUCCESS").read()

def build_disc(folder, drive_letter, disc_name):    #testen, ob der auch Ordner kann
    files = ""    #die ganzen Einzel- und Zusatzdateien
    for file in os.listdir(folder):
        files += "|" + file
    print(files)
    return os.popen("ImGBurn.exe /Mode BUILD /BUILDOUTPUTMODE IMAGEFILE /TESTMODE YES /SRC \"" + files + "\" /DEST " + drive_letter + ": /FILESYSTEM \"ISO9660 + UDF\" /VOLUMELABEL " + disc_name + " /SPEED MAX /EJECT YES /START /CLOSESUCCESS").read()


def burn_disc_layerbreak(folder, drive_letter, disc_name, lb):  #lb für layerbraek byte bei DL DVDs
    return os.popen("ImGBurn.exe /Mode WRITE /SRC " + folder + " /DEST " + drive_letter + ": /VOLUMELABEL " + disc_name + " /LAYERBREAK " + lb + " /SPEED MAX /EJECT YES /START /CLOSESUCCESS").read()


def eject(drive_letter):
    return os.popen("burndisk.exe /eject " + drive_letter + ":").read()

def close_tray(drive_letter):
    return os.popen("burndisk.exe /close " + drive_letter + ":").read()

#print(build_disc("C:/Users/Gerri/Desktop/foldersplitter/disc_temp","E","test"))
#cwd_drive = os.getcwd()[0]





def execute():
    popen = subprocess.Popen("7z.exe a -t7z zipfile.7z Journey.7z", stdout=subprocess.PIPE, universal_newlines=True)
    for stdout_line in iter(popen.stdout.readline, ""):
        print(stdout_line)
    popen.stdout.close()
    return_code = popen.wait()
    if return_code:
        raise subprocess.CalledProcessError(return_code, "7z.exe a -t7z zipfile.7z Journey.7z")

# Example
#execute()


def seven_zip():
    proc = subprocess.run("7z.exe a -t7z zipfile.7z Journey.7z", capture_output=True).stdout
    output = str(proc)
    print(output)
    lines = output.split("\\n")
    print(lines)
    if "Everything is Ok" in output:
        print("fertig")

def unzip():
    proc = subprocess.run("7z.exe x Journey.7z -odatah -y",
                          capture_output=True).stdout  # 7zip is multithreaded :-)
    console = str(proc)
    print(console)
    lines = console.split("\\n")
    print(lines)

print(os.listdir("disc_temp"))