# 自己加卡: cards the user makes

The user can add cards of their own and use them again like the ones in `templates/`. On the page they are the group 「我的賀卡」. Each card belongs to one of the four festivals (also one that has no cards in `templates/` yet), to 其他 (`other`, any other occasion), or to `any`. The page shows it under its own choice only, and an `any` card under all five.

## Where they are kept

In `../../my-files/greeting-cards/`, the user's own folder inside the AI4All folder, next to `skills/`. Make the folder if it is not there. One folder for each card, with two files, and a third if the card has a recording:

```
my-files/greeting-cards/01-grandma-garden/picture.jpg    the picture, square (or .png, .webp)
my-files/greeting-cards/01-grandma-garden/card.md        its details and its video prompt
my-files/greeting-cards/01-grandma-garden/voice.wav      the user's recording for it, as it came (or .mp3, .m4a)
```

- **Never put a card of the user's anywhere in this skill's own folder.** An update removes every picture there that is not on AI4All's list. No update, new card, new festival or removal of this skill touches `my-files/`.
- The id is `my/` and the folder's name: `my/01-grandma-garden`. AI4All's cards never start with `my/`. The name is the next free number and one to three short English words, in small letters with hyphens. Never write over a folder that is there.
- There is no list to keep up. To see the user's cards, look at the folders. A folder without the picture and `card.md` is not a card: `edited/` holds copies an update has kept, and `own-changes.md` is what the user has had changed.
- Write only here and on the user's page. The picture goes to the tool that makes the picture or the video, and nowhere else. Nothing goes to AI4All.

## Three ways to add one

If the user says which way they want, start. A picture that comes with no words, or only with 「自己加卡」 or a name for the card, while the user is making cards, is way 1: do not ask which way. If they say 「自己加卡」 and send no picture, ask in one message. In Chinese:

> 你想怎樣加自己的賀卡？
> 1. **用你的圖片**：拖到賀卡頁的「自己加卡」，或者按一下上載。未有賀卡頁，直接傳給我也可以。
> 2. **由我畫一張**：告訴我想要甚麼畫面。
> 3. **參考一張圖片**：把參考圖傳給我，再告訴我新的畫面要有甚麼。我只參考它的風格，不會照抄。

The user's own pictures come in on the page (`dashboard.md`, "The 自己加卡 tile") or in the chat. A reference comes in through the chat. If you cannot save a picture from the chat as a file, say so and offer the page or way 2.

### 1. The user's own picture

One message from you and one yes from the user are enough. Do not ask anything before that message, unless the picture itself gives you a reason: a watermark or a signature, a famous person, a character that belongs to someone else.

1. Look at the picture. Several at once: get each one ready, and show them together.
2. Make it fit, as in "Is the picture fit for a card?". Turn it the right way up, then crop or add a margin, nothing else: do not retouch it, sharpen it or redraw it. Save it as a new file, at most 2048 pixels a side, without the location data a phone puts in its photos.
3. Go to "Save it". In its step 3, put this after the question: 「加入即表示這張圖片是你自己的，或者你有權使用；圖中的人（小朋友則由家長）亦同意。」 Leave out the part about people when there is nobody in it. The yes answers both. If the user says it is not theirs to use, offer way 2 or 3. If someone in it has not agreed, ask for another picture.

### Pictures the user has put on the page

They are in 我的賀卡 already, so the user has chosen them: make them into cards without asking. The line on the tile has told them about rights and people, so do not ask about that either, unless the picture gives you a reason, as above.

Do it whenever you work with the page, and always before you list videos. Do not watch the page.

1. Get each picture as a file, and its recording if it has one (`dashboard.md`, "How you get the picture"), and look at it.
2. Make it fit as in way 1, step 2, choose the settings as in "Save it", steps 1 and 2, but keep the title, the festival, the wish and the switch for the words on the picture as the user left them, and save the files.
3. Give everyone who has `new/<id>` the new `my/<folder>`, and put the finished card in the place of the new one.
4. If the user has asked for videos, the list in `SKILL.md`, step 3, shows each of these cards with its square picture, title, wish and who speaks. The one yes to that list covers them. If not, just say which cards are ready.
5. A picture that cannot be used stays on the page, marked 未能使用 with the reason in one line. Make no video with it, and say which receivers need another card.

### 2. You make the picture

1. Use your own built-in picture tool, or the one the user has set you up with (`SKILL.md`, "What it needs"). Without one, say so and offer way 1.
2. If the user has said what they want to see, ask nothing more. Choose the rest yourself: a look that suits it, the festival's or the occasion's colours, where the words will go.
3. Say in one line that you are making one picture, and what it uses of their allowance if your tool says so. Then make **one**, with the prompt in "The prompt for a new picture".
4. Look at it yourself first: square, no letters or signature anywhere, an empty area for the words, nothing wrong with hands, legs, eyes or the number of things. If it fails, you may make it again once without asking. After that, show what you have.
5. Show it and ask: 「用這張，還是要改？改一次會再用一次生圖用量。」 Make another only when the user asks. No card is saved and no video is made before they accept a picture.

### 3. A new picture from a reference

The reference shows the style. The new card is not a copy of it.

1. **Take from it only**: the medium and the brushwork, the colours, the light, the mood, how much is left empty. **Do not take**: its subject or characters, its arrangement, its own ornaments and small props (choose others of the same festival), its words, its signature or logo.
2. If the user has not said what the new picture should show, ask that one question. If they say 「照樣整一張」, or want the same thing with a small change, explain that you can follow the style but not copy someone else's card, and ask for another subject.
3. Say what style you see in one line, so that the user can correct it. Then go on as in way 2. Give your tool the reference as a style reference if it takes one. If it keeps copying, leave the reference out and describe the style in words.
4. Put the two side by side before you show the new one. If a person would call it the same card, make it again with another subject or arrangement (this is the one remake that way 2 allows without asking).
5. **The reference is the user's own photo** (if it looks like one, ask whether it is theirs to use and whether the people in it agree; a card or an illustration needs no question): here the new picture may show the same people, pet or place, drawn in another style, if that is what they want. Ask them to check the likeness.
6. Do not keep the reference in the card's folder.

Ways 2 and 3: no famous people, and no characters, brands or logos that belong to someone else.

## The prompt for a new picture

```
A square greeting-card illustration, 1:1. LOOK: {medium, line, texture, colours}.
SUBJECT: {who or what}, {what it is doing}, {where}. {one or two things that belong to the festival or the occasion}.
ARRANGEMENT: the subject sits {where in the picture}, whole, not cut off by the edge. {empty area} is calm, plain background with nothing in it, about a quarter of the picture.
MOOD: {two or three words}.
No letters, words, numbers, signature, logo, watermark, border or frame anywhere.
```

One clear subject is best: it has to move in the video. If it should say the greeting, give it a face with a mouth, looking at the viewer. 1024 × 1024 pixels is enough.

## Is the picture fit for a card?

| What you find | What to do |
|---|---|
| **Not square** | Crop to 1:1 if every person, animal and thing that matters stays whole. If not, put the whole picture on a square of one plain colour taken from its background, and leave the wider margin on one side: that is where the words go. If one side is more than one and a half times the other, a margin would fill too much of the card: crop to the best square part instead, or ask for another picture. Show the version you recommend, say in one line what was cut or added, and make the other one if the user prefers it. |
| **Small**: the shorter side is under 720 pixels | Ask for the original (in a chat app, sent as a file, not as a photo). If there is none, say that the video will look soft, and go on only if they want to. |
| **Words in the picture** | They bend and change in a video. Ask for a version without them, or crop them out if they are at the edge. If the user wants to keep them: locked camera, nothing moves near them, `empty_area: none`. |
| **A watermark, a signature or a shop's logo** | Unless it is the user's own, it is someone else's work. Do not remove or crop out the mark. Offer way 3. |
| **No room for words** | `empty_area: none`, and the video has no text on screen. |

If you have no way to crop, ask the user to crop it to a square on their phone.

## Photos of real people

- The people do not speak. An unseen voice says the greeting, and every mouth stays closed. If the user wants the person to say it, explain that the voice and the mouth would be made up, and keep the unseen voice.
- Movement is small and mostly around them: lights, leaves, steam, a ribbon, hair in a light breeze. Faces keep their features, age and expression. No turning, walking, hugging or waving.
- In every take, compare each face with the photo at the start, the middle and the end. Then ask the user to look closely too: 「請留意人物的樣貌有沒有變，不像就告訴我。」 If a face has changed, make it again with less movement. After two failed takes, say so and offer another card.
- If the video tool refuses the photo, stop. Do not try to get round it with other words or a changed photo. Tell the user the tool did not take it, and offer: another picture with nobody in it, a card you draw (way 2), or one of AI4All's cards.

## Save it

1. Look at the picture and settle these yourself:
   - **title** (`title`): two to six Chinese characters.
   - **festival**: the one the user named or is making cards for. 其他 (`other`) when they are making cards for another occasion, or the picture is plainly for one (a birthday cake). If they named none, take the next of the four to come; they see it in step 3 and can change it. `any` if the picture shows nothing of a festival or an occasion and the user may want it for others too.
   - **who speaks**: a drawn character or a pet, when there is one clear face with a mouth that can be seen. Otherwise, and always with real people, `an unseen voice`.
   - **the wish** (`default_wish`): one line of spoken Cantonese that goes with this picture, 8 to 20 characters, fit for anyone who may get the card. It does not repeat the opening or the 祝賀語. With `any` it names no festival; with `other` it names no festival either, and an occasion only if the picture is plainly for it.
   - **where the words go** (`empty_area`): the calmest part, only background, either wide (at least a third of the width and a seventh of the height) or tall (at least a fifth of the width and a third of the height, such as the plain strip you added beside a photo), with no face, body, hand or paw in it and nothing that will move across it. Say it in words (`the upper left`) and as a box (`[x, y, width, height]`, fractions of the picture from the top left). Look at that part of the picture again by itself to be sure.
   - **text colour**: `dark` on a light part, `white` on a dark one. If neither can be read easily there, choose another part, or `none`.
2. Fill in the file below. Everything between `<` and `>` is yours to write. Leave `{GREETING}`, `{SECONDS}` and `{NAME_NOTE}` as they are: they are filled in for each receiver.
3. Show the user the square picture with the title, the wish, who speaks and the festival, and ask one thing: 「用這些設定加入「我的賀卡」？想改哪一項，直接告訴我。」 Save both files on a yes. If they accepted the picture and these details in one go, that is the yes.
4. Put the card on the page, if there is one, and say it is in 「我的賀卡」 until they delete it.

````
---
id: my/<01-grandma-garden>
title: "<阿嫲的花園>"
made_by: <upload, generated or reference>
made_on: <2026-12-22>
recording: <none, or voice.wav: its voice takes the place of the spoken greeting>
festival: <xmas, new-year, lunar, mid-autumn, other or any>
image: <picture.jpg>
subject: "<grandma's garden in the snow>"
real_people: <yes or no>
greeting_said_by: "<an unseen voice>"
default_wish: "<…>"
empty_area: "<the upper left, or none>"
empty_area_box: <[0.05, 0.04, 0.52, 0.2]>
festival_text: <on or off: whether 聖誕快樂！ and the like show on the picture>
text_colour: <dark or white>
---

```
SYNOPSIS: <A warm festive greeting: one sentence on what happens.>

1 shot, {SECONDS} seconds, one continuous take, no cuts, real time.

FIRST FRAME: the attached picture is the first frame, exactly as it is. The whole video keeps its look: <medium, line, texture, colours>. Same characters, colours and framing from start to end; <a drawing: nothing becomes photoreal | a photo: it stays a real photo, and every face keeps its features, age and expression> and nothing new enters the picture.

NO ON-SCREEN TEXT: no letters, words, numbers, subtitles, captions or logos at any time. <The upper left> stays empty background.

CAMERA: Locked off, no pan, no zoom.

ACTION, in order:
1. <Something around the subject comes to life.>
2. <While the greeting is said: the subject's one small movement.>
3. <A last small touch.> The picture then holds still for the last second.

THE GREETING: <one of the two below>
These are the only words spoken, said once, word for word. No other voices, no added words, never Mandarin. {NAME_NOTE}

VOICE: <a warm, gentle woman's voice, close and unhurried>. Every word is clear, at a natural, relaxed pace.

SOUND: <One or two sounds from the picture> and <a light tune on one or two instruments>. The music stays low under the voice and ends softly on the last second.
```
````

THE GREETING, an unseen voice:

```
After about one second, an unseen voice, close and warm, as if reading a card aloud beside the viewer, says in natural Hong Kong Cantonese:
「{GREETING}」
Nobody in the picture speaks and no mouth moves.
```

THE GREETING, a character:

```
After about one second, <the dog in the red scarf> looks at the viewer and says, in its own voice and from its own mouth, in natural Hong Kong Cantonese:
「{GREETING}」
```

**Writing the action.** Only what is in the picture moves, and nothing comes in from outside it. What is already happening may go on: snow in the picture may keep falling, smoke may rise from a chimney. Three small steps, one thing at a time, that end where they can hold still. Do not show a side of anything that the picture does not show. Nothing crosses the empty area. For a model, open a prompt in `templates/prompts/xmas/`: `04-rainbow-penguin.md` has a character that speaks, `08-hong-kong-tram.md` an unseen voice. With `empty_area: none`, leave out the sentence about the empty part.

## Using one

- **Opening**: that of the festival the user is making cards for, from the table in `SKILL.md`. Under 其他, the receiver's 祝賀語, or none.
- **For one or for many**: the user picks it for one receiver, or says 「全部用這張」 to give it to everyone chosen who has no video yet. It is never drawn at random.
- **The first video is the test.** Nobody has tried this picture before. The first time a card is used, list everyone the user asked for as usual, say which one you make first as a test, and after the yes make only that one. Make the rest when the user is happy with it; no second yes is needed for the same list. If the prompt needed a change, save the change in `card.md`.
- **With a recording**: follow "The user's own recording" in `references/dashboard.md`. A drawn character or a pet says it with its mouth. With real people in the picture it is heard, and nobody's mouth moves. A person made by AI counts as a character, if the user says that is what it is.
- Everything else is as for AI4All's cards: the list and the yes before any video, `references/dashboard.md`, "Making a video", with the words on screen as there, and nothing sent without approval.

## Changing and deleting one

The user does it on the page (改名, 刪除), or tells you in the chat, for example 「將「阿嫲的花園」改名做「外婆家」」 or 「刪除「外婆家」這張卡」.

- **Rename**: change `title` only. The id and the folder keep their names, so that receivers who have the card keep it.
- **Another wish, voice, or place for the words**: change `card.md`. Videos already made stay as they are.
- **Another picture**: a new card.
- **Delete**: say which card, and how many receivers have it chosen, and ask first. If the user pressed 刪除 on the page, the page has asked: do not ask again. Then delete that card's folder, nothing else. Videos already made stay. Receivers still without a video get a card as at the start.
- If the user takes this skill out and adds it again, their cards are still in `my-files/` and go back on the page.
