# Privacy

**English** | [Čeština](docs/cs/PRIVACY.md)

The authors of OpenOars receive nothing from you: no account, no statistics, no pictures, texts, voices or videos. Nothing you make is used for training, unless you decide to send something yourself (see below).

**What stays on your computer**, in the folder of the program: finished videos (`hotovo`), their separate speech, music and sounds (`engine/zdroje`), jobs waiting to be made (`ulohy`), settings, what the program learnt from your edits, your choices between attempts (`engine/poznatky.db`), your add-ons (`doplnky`), the confirmation of the rules (version of the rules and of the program, date and time), and logs. Deleting the folder deletes everything.

**When the program goes online**

| Where | Why | When |
|---|---|---|
| Hugging Face | downloading models and voices | first use of a function |
| GitHub | new version | at start (can be switched off in Settings) and when you update |
| Cloudflare (our mailbox) | a report of an error or an idea | only when you send it with the button |
| PyPI, PyTorch, GitHub | Python and libraries | installation and updates |

These services see your IP address, as with any download, and have their own privacy rules.

**Reports.** You see the text of a report first and it leaves only when you press the button. It holds what you write, the version of the program and the system, the name of the card, the last error and the end of the run log, which may contain names of things from the description of your video; these details can be switched off. It holds no pictures or videos, and your home folder is removed from it. It goes to our mailbox (Cloudflare) and from there to a private place on GitHub that only the author of the program can see. Cloudflare sees your IP address as with any web page, we do not store it. You can ask for a report to be deleted through Issues on GitHub. When the mailbox does not answer, GitHub opens in the browser; there you send the report yourself and it is public.

**Helping with development** (Settings, switched off at the start). When you switch it on, the program remembers which of two attempts you liked better, as a number of the setting and a direction. The button “Send what I found out” shows the exact text first: those numbers, the setting found by night learning, results of the common test (numbers and a random number of your computer), and names of common things from our dictionary that were missing in finished videos (for example “red tractor”) with how many times. No descriptions of videos, pictures or videos are in it. You send it yourself on GitHub, where it is public under your account; you can edit or delete it there. Results of the common test can also be sent automatically, only when you switch it on separately: a random number of your computer and marks of the drawn pictures go to our mailbox, which stores them publicly on GitHub. Your account is not attached; the operator of the mailbox (Cloudflare) sees your IP address like with any web page, we do not store it. The common setting of the model is computed from these choices.

**Teaching add-ons** (`uceni`) runs only on your computer, your videos stay there. **Night learning** and the **check of the picture** also run only here; teaching the check downloads photos of Open Images from Hugging Face and deletes them after use.

**AI marks.** Videos carry the name of the program and a note that they were made with AI. The note in the file also holds the internal name of the video, which contains the date and time it was made. There is nothing about you or your computer.

**Other people's data.** If you put personal data of other people into a video, you are the one responsible for it.
