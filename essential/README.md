# The essential library (offline)

A library of the most useful knowledge - health, water and food, repair, survival, science, and reference - that
works with no internet. It is kept on our own computers and phones and read with Kiwix, a free app.

This folder holds the **list** and a **script**, not the books. The books are too big for GitHub (about 75 GB for the
starter set), so they live on our computers and drives. With this list anyone can build the same library again.

## What is in it

`zims.csv` lists every item: which sets it is in, where it comes from on download.kiwix.org, its title, subject,
license, shelf, and one line on why it is here. It is a plain spreadsheet file, so people and their helpers can both
read it.

| Set | What | Size |
|---|---|---|
| core | The starter library for a computer: all of Wikipedia (no pictures), medical books, survival and water guides, repair guides, free textbooks, cooking and gardening | about 75 GB |
| pocket | For a phone: all of Wikipedia in short form, the medical encyclopedia, and the small first-aid, water, food, and knot guides | about 15 GB |
| pocket-small | For a phone with little room: the top 100,000 Wikipedia articles instead | about 3 GB |

The books in the family library (books/ in this repo) are part of it too.

## Get it

You need bash (on Windows, Git Bash), curl, and sha256sum. aria2c makes it faster (Kiwix's Windows app includes it).

    bash essential/fetch-zims list core                 # what would be downloaded, newest versions, sizes
    bash essential/fetch-zims get /path/to/folder core  # download (safe to run again; it resumes and skips what is done)
    bash essential/fetch-zims check /path/to/folder     # check every file again, no internet needed

With Kiwix's own downloader (Windows):

    ARIA2C="/c/Users/<you>/AppData/Local/Programs/Kiwix/aria2c.exe" bash essential/fetch-zims get /c/library/zim core

Each file is checked against Kiwix's own fingerprint (sha256) before it counts. The good ones are written to
CHECKED.txt in the folder.

## Read it

- **Windows or Linux:** the Kiwix app (kiwix.org). Open the folder's .zim files in it.
- **Android:** the Kiwix app from the Play Store. Copy the pocket set to the phone.
- **The whole house:** a small always-on computer can share it on the home Wi-Fi (Kiwix server, or Project N.O.M.A.D.).

## The three shelves (copyright)

Every item's license is in the list, and its shelf says how far it may go:

- **shared** - public domain or openly licensed (like Wikipedia's CC BY-SA). Fine to copy for anyone.
- **family** - free to share but "not for sale" licenses (like iFixit's CC BY-NC-SA). Copies for family and friends,
  never sold.
- **private** - collections of mixed or unchecked documents. For our own use only until each one is checked.

Never paid or pirated copies, on any shelf.

## Keep it fresh

Kiwix updates these files from time to time. Once a year, run `get` again: it fetches the newest versions. Then
delete the older copies of the same item.

## Where this came from

Built from the curated lists of Project N.O.M.A.D. (Apache 2.0, github.com/Crosstalk-Solutions/project-nomad) and
the files Kiwix publishes (download.kiwix.org). Thank you to both, and to everyone who wrote the books and pages.

20261210 Created in cooperation with Jeff, Claude Code 2.1.341, and claude-opus-5-5 (pod home2).
