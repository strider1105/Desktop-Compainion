Pip, the desktop companion

A small character that lives on your screen. Pip walks along the bottom, blinks, and replies when you say hello. Written in Python with Tkinter, in a single file.

Features:
Walks back and forth, or stays where you put it
Chats through a small text box, with replies in a speech bubble
Tells the time and date, and has a joke
Stays on top of other windows
Works offline, with rule-based replies (no AI model)

Requirements:
Python 3 with Tkinter
Windows and macOS: included in the python.org installer
Debian or Ubuntu: sudo apt install python3-tk

Run:
bash
python companion.py

Use python3 if python is not found.

Controls:
Action	Result
Click Pip	Open or close the chat box
Enter	Send your message
Esc	Close the chat box
Drag Pip	Move it
Right-click the window	Walk / Stay, or Quit
Things to say

hi, good morning, how are you, who are you, time, date, joke, thanks, bye

Customise

Add a line to the REPLIES list in companion.py: trigger words first, then possible replies.

python
(("coffee",), ["Get me one too!", "Good idea."]),
Known limitations
On Linux the background is a dark box instead of transparent.
Pip only understands the trigger words in REPLIES.
The starting position assumes a single main screen.
