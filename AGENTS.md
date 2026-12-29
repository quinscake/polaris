# Editing Polaris

Three things matter most; the rest is in [the rules](POLARIS-HANDBOOK.md#the-rules) (one screen). After them, read only the handbook parts you touch.

1. **Save straight to `main`, with one command:** `node polaris-save.js "What changed, in plain words"`. This is the owner's standing instruction, so don't open a branch or a pull request and don't ask again. It tests, checks for private words, joins what other chats saved meanwhile and pushes. New files go along only if you name them after the message. Allow it up to 10 minutes. For the board, run it from the data repo: `node ../polaris/polaris-save.js "Polaris: what changed"`. On the laptop that folder is the live board: edit `data.json` there as UTF-8, run the same command, and the open Polaris shows it ([The laptop](POLARIS-HANDBOOK.md#the-laptop)).
2. **This repo is public.** Use made-up data. No board content, names, research details, tokens or private screenshots, in files, tests or commit messages.
3. **Never lose work.** Change saved data only through `commit(fn)` or `thQuiet(fn)`. Touch the owner's board only when they ask.

When you're done, say in a line or two what the owner can do now and what you could not check.
