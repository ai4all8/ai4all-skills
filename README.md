# AI4All 技能

把 AI4All 的技能一次加到你的 AI 助理。現時包括：

- **節日賀卡**：為每位親友製作有名字、有廣東話祝福的節日短片賀卡，可以用現成的圖，也可以用你自己的圖片。
- **HK Drama 4ALL**：最新的香港及粵語 AI 劇集和歌曲，按你的喜好推介。

之後有新技能，你的 AI 助理會告訴你，你說要才會加入。你答應的話，每星期會收到一則訊息：AI4All 的新影片、新技能，以及已加入技能的更新。不想收的類別可以隨時關掉，也可以全部停止；設定只存放在你自己的 AI 助理裏。

**安裝：** 把這句說話貼到你與 AI 助理的對話：

> 請按照 https://skills.4all.dev/install.txt 安裝 AI4All 技能

**版權：** © 2026 AI4All，以 [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.zh-hant) 授權。歡迎個人非商業使用並註明出處；不可作商業用途，也不可分享修改後的版本。

## In English

One master skill for AI agents that holds AI4All's skills (made for Muse in WhatsApp; works in any agent that reads `SKILL.md` folders and runs Python).

- `ai4all/`: the master skill, the only folder a user installs. Python 3.8+, no packages needed. Pillow is used for the weekly picture if it is there.
- `skills/<id>/`: the skills the master can add, each with `SKILL.md`, `VERSION` and `about.json`. The master copies one into its own `skills/` folder when the user asks for it.
- `my-files/<id>/` in an installed copy: what the user made with a skill, such as their own greeting cards. The updater refuses any list that names it and never changes or removes it.
- `catalog.json`: the released list. It names the master's files and every skill's files with size and SHA-256. Installed copies read it once a week. With the user's yes they take what is newer: only files that differ, only from that release's tag, only into their own folder, each one checked. New scripts must pass their own check first, and the old files are put back if anything fails. Without that yes, they only tell the user that something newer exists.
- `tests/`: `python3 -m unittest discover tests`
- `tools/release.py`: prepares a release. Adding a greeting card, a drama line or a whole new skill is a release like any other.

**What the weekly message holds.** AI4All's new long videos (from the channel's public feed), any skill the user has not been told of, and a part from each added skill. A skill with scripts gives its own lines; a skill without scripts may carry `weekly.json` with dated reminders.

**Privacy.** The user's settings stay in their own agent. The skills only read public pages; nothing about the user, not even which notices are off, is sent to AI4All.

**Licence.** © 2026 AI4All. [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/): free for personal, non-commercial use with attribution; no commercial use, and no modified versions may be shared. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
