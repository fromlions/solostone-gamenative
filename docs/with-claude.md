# Get help from Claude

This repository carries instructions that let Claude guide you through the setup, one step at a time. It asks about
your PC, your device and what you want, picks the modules that fit, and checks each step with you. Have SoloStone
playing on your PC first ([requirements](requirements.md)); Claude helps you install the other software only if you
ask.

## In a claude.ai chat

Works with any claude.ai account that can connect GitHub. Claude cannot touch your PC or device here: it tells you
what to tap and type, and you tell it (or show it, with a screenshot) what happened.

1. Start a new chat, or a Project if you want to come back to it.
2. Click **+** → **Add from GitHub**, and choose `fromlions/solostone-gamenative`; if it is not listed, paste
   `https://github.com/fromlions/solostone-gamenative`. Add the whole repository.
3. Send:

   > Guide me through installing SoloStone on my Android device with GameNative. Follow AGENTS.md and the
   > solostone-setup skill in this repository.

Claude keeps a **setup card** with what it learned and what is done. Save it: pasting it into a new chat continues
where you left off.

## In Claude Code

In the command line, the desktop app or an editor: Claude runs the commands itself, and asks before it writes to your
device.

1. Clone this repository: `git clone https://github.com/fromlions/solostone-gamenative`.
2. Open Claude Code in that folder: `claude` in a terminal there, or choose the folder in the desktop app.
3. Ask it to set up SoloStone on your Android device.

## Without Claude

Follow the [install guide](install.md).
