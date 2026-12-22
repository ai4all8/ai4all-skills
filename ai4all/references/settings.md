# 通知設定: the user's own settings page

A small page in the user's own space where they switch AI4All's notices off and on. Its choices are kept there and in this skill's `state.json`, on the user's side only. AI4All never sees them.

Build it only if you can make a lasting page that keeps its own saved state, that the user alone can open, and that you can read during a scheduled run (in Muse, a Space). If any of the three is missing, build nothing: the user changes notices by telling you.

## The page

Traditional Chinese, unless the user uses another language with you. One column, made for a phone, light and dark.

- Title 「AI4All 通知設定」, and a line: 「AI4All 每星期傳送一則訊息。你可以只關掉不想收到的類別，下一則訊息起生效。」
- One row with a switch for each entry of `kinds` in the output of `python3 scripts/ai4all.py notices`: its name, and a switch that is on unless its id is in `off`.
- Below them, one button 「全部停止」. Once pressed: 「已停止所有通知，每週的定時工作會自動刪除。其他功能照常使用。」, a button 「重新開啟」, and under it 「如果之後沒有收到訊息，對我說「重新開啟 AI4All 訊息」。」 (once the task is gone, the page alone cannot bring it back). The switches above keep their places.
- Every press is saved at once and shown as saved: 「已儲存」. The page sends nothing anywhere and starts nothing.
- No other links, pictures or sign-in.

## What it stores

`stopped`: true or false. `off`: the list of ids that are switched off. You must be able to read both and to write both.

## Its address

Save it with `python3 scripts/ai4all.py notices --page <address>`, so that the weekly message can link to it. The address you want is the one that opens the page for the signed-in user. It need not be a public link, and do not make one. In Muse it is `https://muse.ai/library/artifacts/<the Space's name in the address bar>`.

## Keeping the two in step

- **The page wins.** Before each weekly message, read `stopped` and `off` from the page and bring the skill in line, as "Weekly message" in `SKILL.md` says.
- When the user tells you in the chat to change a notice, change the skill first, then the page.
- When a skill is added or taken out, add or take out its row.
- If the user deletes the page, run `python3 scripts/ai4all.py notices --page none`. Do not build it again unless they ask.
