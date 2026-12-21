# The page, and making a video

Build the page as a lasting web page with saved state that you can read and the user alone can open. Traditional Chinese. If your tools cannot do that, do the same steps in the chat.

## The page

- **Top**: title 「揀邊個收到{節日}卡」, a festival menu (聖誕節, 新年, 農曆新年, 中秋節; the choice is kept), progress 「已揀 N 人 · 已寄出 M 人」.
- **Side menu** (tabs on a phone), each list with its count and how many are chosen:
  1. **自己加名**: My list. Always there, first, and the list shown when the page opens with no other.
  2. **IG**: Mutual / Following / Followers. Only once the Instagram list has been fetched.
  3. **WhatsApp**: Most Recent (last three months) / Within 1 year / Groups (the groups the user picked). Only once the user has asked for WhatsApp and the list has been read.

  The main area shows the chosen list only. Choices stay when the list changes. The page scrolls as one.
- **Tools**: search by name or @username; 全選呢組 / 全部取消 for the list shown; 只睇已揀; 只睇未寄出.
- **自己加名**: above the list, a name box with 加入 (Enter adds too, and the box is ready for the next name) and a line, 「輸入名字，逐個加入。影片做好後，由你自行下載和分享。」 A name added is chosen at once. Each row can be renamed or taken out; ask first if it already has a video. Two people may have the same name. When empty: 「未有收件人，先加入一個名字。」
- **Following**: a note above the list, 「對方未追蹤你，Instagram 暫時不能直接傳送影片，要由你自行傳送。」 These receivers never join a sending batch.
- **寄送批次** (Instagram lists only): the next batch (chosen, approved, not sent, at most five), 已寄出 / 未寄出 counts, 「全部已寄出」 when none are left.
- **A receiver's row** (two columns on a computer, one on a phone): checkbox, initial, name, @username (WhatsApp: 最後聯絡 date; 自己加名: neither), 已自訂 mark; when chosen, the card's thumbnail and title and a 自訂 button; when sent, 已寄出 with date, time and batch. Marks: 群組, 「IG + WhatsApp」.
- **自訂 panel** (opens under the row):
  - the card, large, with the on-screen text laid over it; arrows to change card; 隨機再抽 (which leaves out the couple cards, like the first draw); a grid of all cards with real thumbnails and titles;
  - 名稱, 預設訊息 with its switch, 自訂訊息, 額外 video 生成指示, 畫面顯示英文名; the live greeting line; saved automatically, 已自動儲存;
  - **影片預覽**: a player, or 「未有預覽」; a comment box 「邊度要改？」 with **儲存留言**, then 「已儲存，返去對話叫我生成」. Do not label it 重新生成: the page cannot start anything; **可以寄出**, which the user presses when they are happy with the video (Instagram lists only); **下載影片**, on every list, the file named after the receiver;
  - **寄送狀態**: 已寄出 with its time, or 未寄出; for 自己加名 and WhatsApp, 已準備 once the video is there; a switch for cards sent by hand.
- **Several at once**: for 自己加名 and WhatsApp, a list of the videos that are ready, each with 下載影片, and 已準備 / 未準備 counts, in the place where Instagram has 寄送批次.
- **A festival with no cards**: 「這個節日的賀卡尚未推出。」

## What it stores

For each receiver and festival: `id`, `source` (manual, instagram, whatsapp), `username`, `displayName`, `category` (manual, mutual, followers-only, following-only, recent, year, group), `cardName`, `useDefault`, `defaultMessage`, `customMessage`, `additionalInstruction`, `assignedCardId`, `showEnglishNameOnScreen`, `previewComment`, `regenerateRequested`, `previewStatus`, `approved`, `preparedAt`, `sentAt`, `sentBatch`, `sentCardId`. `selected` and `alsoInBoth` are shared by all festivals.

What you need to be able to do with it: read the choices and settings, read the next batch, add a name to 自己加名, put a preview in, mark cards prepared or sent. If you change the festival shown in order to read it, change it back.

## Look

Watercolour paper, light in both themes: ivory #F8F3E9, ink #2E2C29, taupe for second text, gold #C2A15C only for what is chosen, progress and marks. Text contrast 4.5:1 or more. A serif that has Traditional Chinese for titles and card names, a clean sans for the rest. Drawn icons, no emoji. Movement 200 to 300 ms, none if the user's device asks for less. `assets/header-watercolor-winter.jpg` is the header for winter festivals. Or restyle it as the user likes.

## Making a video

1. The first frame is `templates/images/<festival>/<card>.jpg`, 1:1, exactly as it is. Sound on.
2. The prompt is in `templates/prompts/<festival>/<card>.md`. Fill in `{GREETING}`, `{SECONDS}` and `{NAME_NOTE}` as `templates/README.md` says. If your video tool cannot make a clip that long, shorten the message, not the speaking time.
3. **On-screen text.** Replace the prompt's whole `NO ON-SCREEN TEXT` paragraph with this one, filled in from the card's `empty_area` and `text_colour` and the festival's two lines:

   ```
   ON-SCREEN TEXT: in {empty_area}, in {text_colour} lettering that suits the picture, exactly these lines and nothing else:
   聖誕快樂！
   Merry X'mas
   May
   They appear gently while the greeting is spoken and stay to the end. "May" is written letter by letter. No other letters, words, numbers, subtitles, captions or logos at any time.
   ```

   Leave out the name line, and the sentence about it, when there is no English name or the switch is off. If the user wants no text, keep the prompt as it is.
4. The spoken message is never shown as subtitles. Chinese on screen is written left to right, like the greeting line, and kept to a few characters. Spell a phrase the user adds character by character in the prompt.
5. An unseen voice is a woman's unless the user wants another: change the VOICE line.
6. Look at frames from the middle and the end of every take: each line exact, no missing, doubled or wrong character, nothing extra. Make a failed take again. If the text fails twice, make the card with no text and tell the user.
7. Keep the size the tool gives, 720p or better.
