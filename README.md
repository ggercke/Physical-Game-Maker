# Physical Game Maker

Physical Game Maker (PGM) is a small GUI tool to make physical copies of your digital GOG games. It takes all the games files, bundles them together until they fill up the capacity of a chosen optical disc size and then zips them to save space.
The capacity that is saved by the compression is then filled up with a new bunch of files, which is zipped again and so on until the disc is really full-full. If one disc is not enough it pack the rest onto a new disc in the same manner.
You can choose from many different sizes of optical media from a 700mb CD up to 50gb BD. 
The tool automatically scans for installed games in GOGs standard folders C:\Program Files (x86)\GOG Galaxy\Game and X:\GOG games where X:\ is any drive in your PC (excluding network drives because they really slow down the scanning if the are not attached).
If you have any other DRM free game or a GOG game in a non-standard location, you can choose any folder you want to backup.
The second part of the tool is the installer, it is put onto the dis with the games files and started via Window's autorun (if you have it enabled). It again scans for the aforementioned GOG folders and presents you a drive letter to install on or lets you choose a custom folder of your liking. You can add a picture like a game cover or an artwork, that gets displayed during the installation, like it was done in the real physical games from back then.

## Dependencies and inner workings

The tool itself is entirely written in python and made into a binary via PyInstaller. Since there are no easy multi-threaded compression packages on python that I know of, the tool relies on 7zip and its CLI interface, so you need to provide your own copy of 7z.exe.
For burning the compressed game onto a disc, PGM relies on Imageburn, since it too, has an CLI interface that is easily usable via python.
You need both executables in the PGM folder:
- 7z.exe        (https://www.7-zip.org/)
- ImgBurn.exe   (https://www.imgburn.com/)

## Development and use of AI
I originally wrote the program fully by hand in 2024 or so. I was inspired by a similar project on GitHub, that splitted a folder onto several discs, but that was only for Linux and did not use any compression.
I cant remember or find the project now, or I would give credit. I originally took the file scanning and splitting part but then rewrote it entirely. 
Now in 2026 I revived my code and mainly optimised the GUI with visualtkinter (https://visualtkinter.com) and optimized some parts of the code with the help of ChatGPT, the modified functions are marked in the code. 
It helped me reduce major slowdown, by showing me how to skip network drives and how to optimize the game scanning by upgrading listdir with scandir, that I didn't know about.
The code for opening and closing the drive try is entirely done by ChatGPT and uses some kernel32 calls I have now idea of how they work. 
I originally used another burning tool (burndisk.exe) for opening the tray, because googling did not give me any solution how to do that in python and Imagburn does not have that function. With the AI code, the tray can now both be opened and closed.
The rest of the code is still hand coded in my style so it is probably a bit messy, especially since it uses a lot of global variables, because I didn't now any other way of getting a output of tkinter button press called functions back then.

Used compositions of <a target="_blank" href="https://icons8.com/icons">Icons8</a> Icons from <a target="_blank" href="https://icons8.com">Icons8</a>
