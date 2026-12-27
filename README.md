# NotesGary

A notes app for iPhone, iPad and Mac (it shows up as "NoteApps").
Needs iOS/iPadOS 17 or macOS 14, or newer.

- Write notes, or sketch with a finger or Apple Pencil
- Sort them into folders, give them colors, pin the important ones to the top
- Search everything
- Works offline, and syncs between your devices through iCloud
- New users get a folder of conversation "Openers" with a button to copy them for Hinge

## Running it

Open `NotesGary.xcodeproj` in Xcode, pick your iPhone, iPad, a simulator, or
**My Mac (Mac Catalyst)** at the top, and press Run.

Shortcuts on Mac, or iPad with a keyboard: ⌘N new note, ⇧⌘N new drawing, ⌘E edit, ⌘S save,
⌘R sync.

**Before releasing through TestFlight or the App Store:** folders and drawings use two new
iCloud fields, `folder` and `drawing`. Run the app from Xcode and save one note that has both
a folder and a drawing. Then, in the [CloudKit Console](https://icloud.developer.apple.com),
check that the `Note` type has a *Queryable* index on `recordName`, and choose
**Deploy Schema Changes**. Until then, released builds can't upload notes that use folders or
drawings (those notes stay safe on the device).

## Tests

    swiftc NotesGary/NoteLibrary.swift Tests/main.swift -o /tmp/notetests && /tmp/notetests

## Other files

`web 3.py`, `stacklogic.py` and `Untitled.sh` are separate website projects. `web 3.py` needs
the `SMTP_PASS` environment variable set on the server to send email.
