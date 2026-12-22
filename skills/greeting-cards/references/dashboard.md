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
  - the card, large, with the on-screen text laid over it; arrows to change card; 隨機再抽 (which leaves out the couple cards and the user's own, like the first draw); a grid of all cards with real thumbnails and titles;
  - in the same grid, after AI4All's cards, the group **我的賀卡**: the user's own cards for this festival or for any, each with its title and **全部用這張**, which first asks 「為 N 人換成這張？」 and then gives the card to everyone chosen in the list shown who has no video yet. Last in the group, on a row of its own and across the whole width, the tile **自己加卡**: see "The 自己加卡 tile". Under the group: 「想改名或刪除，在對話告訴我。」
  - 名稱, 預設訊息 with its switch, 自訂訊息, 額外 video 生成指示, 畫面顯示英文名; the live greeting line; saved automatically, 已自動儲存;
  - **影片預覽**: a player, or 「未有預覽」; a comment box 「邊度要改？」 with **儲存留言**, then 「已儲存，返去對話叫我生成」. Do not label it 重新生成: the page cannot start anything; **可以寄出**, which the user presses when they are happy with the video (Instagram lists only); **下載影片**, on every list, the file named after the receiver;
  - **寄送狀態**: 已寄出 with its time, or 未寄出; for 自己加名 and WhatsApp, 已準備 once the video is there; a switch for cards sent by hand.
- **Several at once**: for 自己加名 and WhatsApp, a list of the videos that are ready, each with 下載影片, and 已準備 / 未準備 counts, in the place where Instagram has 寄送批次.
- **A festival with no cards of AI4All's**: 「這個節日的賀卡尚未推出，你可以先用自己的卡。」 with 我的賀卡 and its 自己加卡 tile below.
- **The user's own cards on the page**: they are kept in `../../my-files/greeting-cards/` (see `custom-cards.md`), and the page shows them. Whenever you build, open or change the page, look at the folders there and bring 我的賀卡 in line. If the page was made before there was such a group, or its 自己加卡 tile is not as described here, bring that part up to date, also when the user says 「更新賀卡頁」, and leave everything the user has filled in as it is.

## The 自己加卡 tile

The user's picture goes into the chat, not into the page: a picture dropped on the page stays there, and you cannot take it out again as a file. So the tile tells the user where to drop it.

- On a computer: 「在這一頁旁邊打開對話，把圖片拖進對話，就可以加成賀卡。」 If you know which button opens the chat there, name it. On a phone: 「返去對話，把圖片傳給我，就可以加成賀卡。」 Below it, smaller: 「想由我畫一張，或者參考一張圖片的風格，在對話告訴我。」
- It is a note, not a drop area: no upload button and no dashed border.
- If the user drops a picture on the page all the same, the browser must not open it or leave the page, and the tile shows for a moment: 「請把圖片放進對話，不是這一頁。」
- When the card is saved, put it in 我的賀卡 at once, so that the user sees it appear beside the chat.

## What it stores

For each receiver and festival: `id`, `source` (manual, instagram, whatsapp), `username`, `displayName`, `category` (manual, mutual, followers-only, following-only, recent, year, group), `cardName`, `useDefault`, `defaultMessage`, `customMessage`, `additionalInstruction`, `assignedCardId`, `showEnglishNameOnScreen`, `previewComment`, `regenerateRequested`, `previewStatus`, `approved`, `preparedAt`, `sentAt`, `sentBatch`, `sentCardId`. `selected` and `alsoInBoth` are shared by all festivals.

`assignedCardId` and `sentCardId` are `<festival>/<card>` for AI4All's cards and `my/<folder>` for the user's own.

What you need to be able to do with it: read the choices and settings, read the next batch, add a name to 自己加名, put a preview in, add, rename or take out a card in 我的賀卡, mark cards prepared or sent. If you change the festival shown in order to read it, change it back.

## Look

Watercolour paper, light in both themes: ivory #F8F3E9, ink #2E2C29, taupe for second text, gold #C2A15C only for what is chosen, progress and marks. Text contrast 4.5:1 or more. A serif that has Traditional Chinese for titles and card names, a clean sans for the rest. Drawn icons, no emoji. Movement 200 to 300 ms, none if the user's device asks for less. `assets/header-watercolor-winter.jpg` is the header for winter festivals. Or restyle it as the user likes.

## Making a video

1. The first frame is `templates/images/<festival>/<card>.jpg`, 1:1, exactly as it is. Sound on. For a card of the user's own (`my/<folder>`), it is the picture in `../../my-files/greeting-cards/<folder>/`.
2. The prompt is in `templates/prompts/<festival>/<card>.md`, or for a card of the user's own in its `card.md`. Fill in `{GREETING}`, `{SECONDS}` and `{NAME_NOTE}` as `templates/README.md` says. If your video tool cannot make a clip that long, shorten the message, not the speaking time.
3. **On-screen text.** Replace the prompt's whole `NO ON-SCREEN TEXT` paragraph with this one, filled in from the card's `empty_area` and `text_colour` and the festival's two lines:

   ```
   ON-SCREEN TEXT: in {empty_area}, in {text_colour} lettering that suits the picture, exactly these lines and nothing else:
   聖誕快樂！
   Merry X'mas
   May
   They appear gently while the greeting is spoken and stay to the end. "May" is written letter by letter. No other letters, words, numbers, subtitles, captions or logos at any time.
   ```

   Leave out the name line, and the sentence about it, when there is no English name or the switch is off. If the user wants no text, or the card's `empty_area` is `none`, keep the prompt as it is.
4. The spoken message is never shown as subtitles. Chinese on screen is written left to right, like the greeting line, and kept to a few characters. Spell a phrase the user adds character by character in the prompt.
5. An unseen voice is a woman's unless the user wants another: change the VOICE line.
6. Look at frames from the middle and the end of every take: each line exact, no missing, doubled or wrong character, nothing extra. Make a failed take again. If the text fails twice, make the card with no text and tell the user. With real people in the picture, also follow "Photos of real people" in `custom-cards.md`.
7. Keep the size the tool gives, 720p or better.

### The user's own recording

The user can send a recording in the chat (「用我段錄音」, 「用我把聲」, an mp3 or a voice memo) to be the voice of a card, any card, instead of a generated voice. It takes the place of the whole spoken greeting: do not add the opening, the wish or the name.

1. Ask once, if you do not know: 「這段錄音是你自己的聲音，或者對方同意你使用嗎？」 If not, do not use it. No famous voices.
2. Write down its length. The video is that long plus about 2 seconds, in whole seconds, 8 at least: the voice starts after 1 second, and the picture holds still at the end. If that is longer than your video tool can make, or than 15 seconds, ask for a shorter recording. Do not speed it up or cut it.
3. A recording that says a name is for that receiver only. One without a name can go to several. Show the words you hear and ask the user to correct them. Your transcript may turn Cantonese into other words, so never put it on screen. The words on screen stay the festival's lines, as above.
4. **A character says it**, when the card's `greeting_said_by` is a character. Video tools often take no sound file, so put the recording in a video first: an mp4 of the card's picture standing still, as long as the card, with the recording starting at 1 second and silence around it. Give the tool the card's picture as the first frame and this mp4 as the video reference. In the prompt, replace the paragraphs `THE GREETING`, `VOICE` and `SOUND` with:

   ```
   THE GREETING: the only sound is the sound track of the reference video, kept exactly as it is. {the owl} looks at the viewer and says it, its mouth moving with the voice and closed in every pause and after the last word. No other voice, no music, no added words.
   ```

5. **An unseen voice says it**, always so with real people in the picture. Make the video as usual with no voice, or take one that is already made, and put the recording in place of its whole sound track. The picture is not made again. Nobody's mouth moves.
6. Compare the finished sound with the recording. If the tool changed the voice, put the recording back in place of the sound track. Then ask the user to watch and listen once.
7. If you cannot make the mp4, or your tool takes no video reference, use 5 with a card that has an unseen voice, and say so.

The recording goes to your own video tool and nowhere else.
