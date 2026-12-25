# The page, and making a video

Build the page as a lasting web page with saved state that you can read and the user alone can open. Traditional Chinese. If your tools cannot do that, do the same steps in the chat.

## The page

- **Top**: title 「揀邊個收到{節日}卡」, a festival menu (聖誕節, 新年, 農曆新年, 中秋節, 其他; the choice is kept; under 其他 the title is 「揀邊個收到賀卡」), progress 「已揀 N 人 · 已寄出 M 人」.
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
  - the card, large, with the words on it exactly as the video will have them (see "The words on the picture"); arrows to change card; 隨機再抽 (which leaves out the couple cards and the user's own, like the first draw); a grid of all cards with real thumbnails and titles;
  - in the same grid, after AI4All's cards, the group **我的賀卡**: the user's own cards for this festival or for any, each with its title and **全部用這張**, which first asks 「為 N 人換成這張？」 and then gives the card to everyone chosen in the list shown who has no video yet. Last in the group, on a row of its own and across the whole width, the tile **自己加卡**: see "The 自己加卡 tile". Each of the user's own cards has 改名 and 刪除 on it; 刪除 asks first and says how many receivers have the card.
  - 名稱, 預設訊息 with its switch, 自訂訊息, under 其他 only 祝賀語 and 英文祝賀語 (see "其他: the user's own greeting"), 額外 video 生成指示, 畫面文字 ("The words on the picture"); the live greeting line; saved automatically, 已自動儲存;
  - **影片預覽**: a player, or 「未有預覽」; a comment box 「邊度要改？」 with **儲存留言**, then 「已儲存，返去對話叫我生成」. Do not label it 重新生成: the page cannot start anything; **可以寄出**, which the user presses when they are happy with the video (Instagram lists only); **下載影片**, on every list, the file named after the receiver;
  - **寄送狀態**: 已寄出 with its time, or 未寄出; for 自己加名 and WhatsApp, 已準備 once the video is there; a switch for cards sent by hand.
- **Several at once**: for 自己加名 and WhatsApp, a list of the videos that are ready, each with 下載影片, and 已準備 / 未準備 counts, in the place where Instagram has 寄送批次.
- **A festival with no cards of AI4All's**: 「這個節日的賀卡尚未推出，你可以先用自己的卡。」 with 我的賀卡 and its 自己加卡 tile below.
- **The user's own cards on the page**: they are kept in `../../my-files/greeting-cards/` (see `custom-cards.md`), and the page shows them. Whenever you build, open or change the page, first do to the folders what the user has done on the page (改名, 刪除, new pictures), then bring 我的賀卡 in line with the folders.

## Bringing an older page up to date

A page made with an older version of this skill lacks what came later. Update it when the user says 「更新賀卡頁」, or says yes to your offer.

1. Do all of it in one go, not only what the last update brought: every festival and 其他 in the menu, every card in `templates/index.md` under its own festival, the 自己加卡 tile with its upload and form, the recordings, and the words on the picture. Go through this file from top to bottom and compare.
2. Leave everything the user has filled in as it is: receivers, who is chosen, which card they have, messages, recordings, videos, what is sent, and the festival shown. Count them before and after.
3. Make no video and no picture for this. When it is done, say in a few lines what was added, and that the user's own entries are unchanged.

## The 自己加卡 tile

The user puts pictures of their own into the page here, by dropping or uploading them. Nothing has to be said or sent in the chat, and the page does not send them there.

- **The tile**: 「把圖片拖到這裏，或者按一下上載」, on a phone 「按一下上載圖片或拍照」. Below it, smaller: 「JPG、PNG 或 WebP。請用你自己的，或者你有權使用的圖片；圖中的人（小朋友則由家長）亦要同意。」 It takes a dropped, chosen or pasted picture, and several at once. It changes colour while a picture is over it. A picture dropped beside the tile must not make the browser leave the page.
- **The form**: under the tile, 「待加入的賀卡（1）」 with one form for each picture: the picture, 「賀卡名稱（可留空）」 (never filled in with the file's name), 「適用節日」 (the festival shown, 其他, or 全部節日), 「祝福語（可留空）」, 「錄音（可留空）」 (see "Recordings on the page"), a switch 「畫面顯示節日祝賀語」 (see "The words on the picture"), and the buttons **加入賀卡** and **取消**.
- **After 加入賀卡**: it is a card in 我的賀卡 at once, marked 新加入, and can be chosen for a receiver or with 全部用這張 like any other card. If the wish was left blank, the greeting line shows the opening and the name until you have written one, and 自訂訊息 works as usual.
- **How it is kept**: the page turns the picture the right way up and saves it as JPEG with the longest side 2048 pixels at most, never larger than the original. This also leaves out the location data a phone puts in its photos. If a picture cannot be opened: 「未能開啟這張圖片，請改用 JPG 或 PNG。」 If it cannot be saved: 「未能儲存，請再試一次。」 Never show a card that is not saved.

**How you get the picture.** You may fetch any picture or recording the user has put on the page whenever you need it, without asking.

1. Give the page an action that returns one picture or recording, whole, as base64 text, with its size and SHA-256. If the answer is shorter than 150 KB, the action fills it up to that with meaningless text in a field of its own.
2. Call it. A long answer from a tool is usually saved for you as a file (seen from 100 KB up): that is what the filling is for. With a small program, take the base64 out of that file, write the picture or the recording, and compare the SHA-256.
3. Never copy the text out yourself, and never ask for it in pieces: one wrong letter spoils the file. If you have a tool that takes a file straight from the page, use that instead.

When you have built or changed the tile, do this once with a small picture of your own, then take it away. Only if it cannot be made to work, leave out the tile's upload and show 「把圖片傳給我，就可以加成賀卡。」

## Recordings on the page

The user's own voice in the video, instead of a generated one. They upload it here; nothing has to be sent in the chat. Build this with the page, not only when the user asks for it.

- **For one receiver**: in the 自訂 panel, under 自訂訊息, 「用自己的錄音（可留空）」. It works with every card, AI4All's too. Beside it **全部用這段錄音**, which first asks 「為 N 人換成這段錄音？錄音如有讀出名字，只適合那一位。」 and gives it to everyone chosen in the list shown who has no video yet.
- **For one of the user's own cards**: 「錄音（可留空）」 in the form for a new card, and on the card afterwards. Everyone who gets the card hears it. A receiver's own recording goes before the card's.
- **What it takes**: a file dropped on it or chosen: 「把錄音拖到這裏，或者按一下上載」, and smaller, 「WAV、MP3 或 M4A，最長 13 秒。請用你自己的聲音，或者對方同意你使用的錄音。」 Then a player, the length and 移除. Keep the file exactly as it is. Too long: 「錄音要在 13 秒以內，請剪短再上載。」 Cannot be played: 「未能開啟這段錄音，請改用 WAV、MP3 或 M4A。」 Do not show a record button: pages like this often have no microphone.
- **What it does**: it takes the place of the whole spoken greeting. While there is one, the greeting line shows 「影片會用你的錄音，不會讀出以上訊息。」, and the name and message fields are greyed out but keep what is in them.

You get the file as in "How you get the picture". What you do with it is in "The user's own recording".

## 其他: the user's own greeting

Under 其他 the 自訂 panel has two more fields, after 自訂訊息. Under the four festivals they are not shown.

- 「祝賀語（可留空）」, with 「例如：生日快樂！」 in the empty field, and under it 「會讀出，也會顯示在畫面上。建議八個字以內，太長影片容易寫錯。」
- 「英文祝賀語（可留空）」, with 「例如：Happy Birthday」 in the empty field, and under it 「只會顯示在畫面上。」
- **套用到所有人** beside them, which first asks 「為 N 人套用這個祝賀語？」 and gives both to everyone chosen in the list shown who has no video yet.

The live greeting line puts the 祝賀語 where a festival has its opening, and leaves the place empty when there is none.

## The words on the picture

The festival's two lines (聖誕快樂！ / Merry X'mas) and the English name. Under 其他, the user's 祝賀語 and 英文祝賀語 take the place of the festival's lines. The user decides whether they are there and where. They are only what is seen: switching them off changes nothing in what is said.

- **畫面文字**, a part of the 自訂 panel, has:
  - a switch **節日祝賀語**, with the festival's words beside it so that the user knows what it is about: 「聖誕快樂！ / Merry X'mas」. On at first. Under 其他 it is called **祝賀語** and shows the user's own words; while both are blank it is greyed out, with 「未寫祝賀語」;
  - a switch **英文名**. On at first;
  - **文字位置**: 自動, 左上, 上方, 右上, 左邊, 右邊, 左下, 下方, 右下. 自動 at first;
  - **套用到所有人**, which first asks 「為 N 人套用這些畫面文字設定？」 and does it for everyone chosen in the list shown who has no video yet.

  Each switch works by itself. With one off, only the other's words show. With both off there are no words on the picture. The preview changes at once.
- **自動 is the card's own place**: inside its `empty_area_box`, in its `text_colour`, all lines whole and as large as the place allows. Never a fixed place of the page's own. In a narrow, tall place, such as the plain strip beside a photo, put them on more lines, broken between words: first 聖誕, then 快樂！, then Merry, then X'mas. A mark such as ！ or ， stays on the line of the word before it and never stands alone: keep 快樂！ together as one piece that cannot break, and make the letters a little smaller if it does not fit. In a low, wide place, put the two side by side on one line.
- **Never over a face, a person or the main thing in the picture**, and always in a colour that reads well there: dark on a light part, white on a dark one.
- **A card with `empty_area: none`, and a picture the user has just added**: 節日祝賀語 is off at first, so no words appear. The user can switch it on and choose a place. If they have not touched it, switch it on when you have made the picture into a card and found a good place.
- **For one of the user's own cards**, the switch in its form, and on the card afterwards, is where everyone who gets the card starts. A receiver's own setting goes before it.

## What it stores

For each receiver and festival: `id`, `source` (manual, instagram, whatsapp), `username`, `displayName`, `category` (manual, mutual, followers-only, following-only, recent, year, group), `cardName`, `useDefault`, `defaultMessage`, `customMessage`, `recording`, `additionalInstruction`, `assignedCardId`, `showFestivalText`, `showEnglishNameOnScreen`, `textPlace`, and under 其他 `greetingText` and `greetingTextEn`, `previewComment`, `regenerateRequested`, `previewStatus`, `approved`, `preparedAt`, `sentAt`, `sentBatch`, `sentCardId`. `selected` and `alsoInBoth` are shared by all festivals.

For each of the user's own cards: `id`, `title`, `festival`, `wish`, `picture`, `recording`, `showFestivalText`, `textPlace`, `status` (new, ready, or not usable with a `note`), `renamedAt`, `deletedAt`, `addedAt`.

`assignedCardId` and `sentCardId` are `<festival>/<card>` for AI4All's cards, `my/<folder>` for the user's own, and `new/<id>` for a picture you have not made into a card yet.

What you need to be able to do with it: read the choices and settings, read the next batch, add a name to 自己加名, put a preview in, add, rename or take out a card in 我的賀卡, get a picture or a recording the user has put there as a file, change `new/<id>` into `my/<folder>` for everyone who has it, mark cards prepared or sent. If you change the festival shown in order to read it, change it back.

## Look

Watercolour paper, light in both themes: ivory #F8F3E9, ink #2E2C29, taupe for second text, gold #C2A15C only for what is chosen, progress and marks. Text contrast 4.5:1 or more. A serif that has Traditional Chinese for titles and card names, a clean sans for the rest. Drawn icons, no emoji. Movement 200 to 300 ms, none if the user's device asks for less. `assets/header-watercolor-winter.jpg` is the header for winter festivals. Or restyle it as the user likes.

## Making a video

1. The first frame is `templates/images/<festival>/<card>.jpg`, 1:1, exactly as it is. Sound on. For a card of the user's own (`my/<folder>`), it is the picture in `../../my-files/greeting-cards/<folder>/`.
2. The prompt is in `templates/prompts/<festival>/<card>.md`, or for a card of the user's own in its `card.md`. Fill in `{GREETING}`, `{SECONDS}` and `{NAME_NOTE}` as `templates/README.md` says. If your video tool cannot make a clip that long, shorten the message, not the speaking time.
3. **On-screen text.** Take it from the receiver's 畫面文字: the festival's two lines (under 其他, whichever of 祝賀語 and 英文祝賀語 are filled in) only if 節日祝賀語 is on, the name only if 英文名 is on and there is an English name, in the place chosen under 文字位置, or with 自動 in the card's `empty_area` and `text_colour`. If there is anything to show, replace the prompt's whole `NO ON-SCREEN TEXT` paragraph with this one, with the lines that are left and broken as on the page:

   ```
   ON-SCREEN TEXT: in {empty_area}, in {text_colour} lettering that suits the picture, exactly these lines and nothing else:
   聖誕快樂！
   Merry X'mas
   May
   They appear gently while the greeting is spoken and stay to the end. "May" is written letter by letter. No other letters, words, numbers, subtitles, captions or logos at any time.
   ```

   Give every line of text a line of its own, as here. Never join two with 「/」 or another mark: the tool would draw the mark on the picture. The 「/」 between the Chinese and the English is only for the switch on the page. A mark such as ！ stays with the word before it.

   Without a name line, leave out the sentence about it too. A paragraph `NUMERALS IN THE PICTURE` stays in the prompt in every case. If nothing is to show, keep the prompt as it is: it asks for a picture without text.
4. The spoken message is never shown as subtitles. Chinese on screen is written left to right, like the greeting line, and kept to a few characters. Spell a phrase the user adds character by character in the prompt.
5. An unseen voice is a woman's unless the user wants another: change the VOICE line.
6. Look at frames from the middle and the end of every take: each line exact and in its place, no missing, doubled or wrong character, nothing extra. On a card with `numerals_in_picture`, the 2027 belongs to the picture: it must be there, whole and unchanged. Where the user has switched the words off, any letter that appears is a failed take. Make a failed take again. If the text fails twice, make the card with no text and tell the user. With real people in the picture, also follow "Photos of real people" in `custom-cards.md`.
7. Keep the size the tool gives, 720p or better.

### The user's own recording

The user can upload a recording on the page ("Recordings on the page"), or send one in the chat (「用我段錄音」, 「用我把聲」, a WAV, an mp3 or a voice memo), to be the voice of a card, any card, instead of a generated voice. It takes the place of the whole spoken greeting: do not add the opening, the wish or the name. Before you list videos, look at every receiver and card for one.

**Your video tool may take no sound file. Do not tell the user it cannot be done, and do not have a voice generated instead: put the recording in an mp4 first (step 4), or lay it over the finished video (step 5).**

1. The page has told the user whose voice it may be. For one sent in the chat, ask once, if you do not know: 「這段錄音是你自己的聲音，或者對方同意你使用嗎？」 If not, do not use it. No famous voices.
2. Write down its length. The video is that long plus about 2 seconds, in whole seconds, 8 at least: the voice starts after 1 second, and the picture holds still at the end. If that is longer than your video tool can make, or than 15 seconds, ask for a shorter recording. Do not speed it up or cut it.
3. A recording that says a name is for that receiver only. One without a name can go to several. Show the words you hear in the list of videos, for the user to correct. Your transcript may turn Cantonese into other words, so never put it on screen. The words on screen follow 畫面文字, as above.
4. **A character says it**, when the card's `greeting_said_by` is a character. Put the recording in a video first: an mp4 of the card's picture standing still, as long as the card, with the recording starting at 1 second and silence around it. Give the tool the card's picture as the first frame and this mp4 as the video reference. In the prompt, replace the paragraphs `THE GREETING`, `VOICE` and `SOUND` with:

   ```
   THE GREETING: the only sound is the sound track of the reference video, kept exactly as it is. {the owl} looks at the viewer and says it, its mouth moving with the voice and closed in every pause and after the last word. No other voice, no music, no added words.
   ```

5. **An unseen voice says it**, always so with real people in the picture. Make the video as usual with no voice, or take one that is already made, and put the recording in place of its whole sound track. The picture is not made again. Nobody's mouth moves.
6. Compare the finished sound with the recording. If the tool changed the voice, put the recording back in place of the sound track. Then ask the user to watch and listen once.
7. If you cannot make the mp4, or your tool takes no video reference, use 5 with a card that has an unseen voice, and say so.

The recording goes to the tool that makes the video, and nowhere else.
