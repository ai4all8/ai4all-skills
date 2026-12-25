# Greeting cards: pictures and video prompts

A collection of greeting-card pictures, for festivals and for any other occasion, each paired with a video prompt template. A video model given one picture as the first frame, together with its prompt, makes a short greeting video in which the greeting is spoken in Cantonese.

It holds pictures and text only. The steps, from the request to the finished video, are in `SKILL.md`, one folder up.

## What is here

```
README.md                    this file: how a pair works
index.md                     every card available now, by festival
images/<festival>/<card>.jpg     the pictures, square, no greeting on them
prompts/<festival>/<card>.md     the video prompt template for the picture of the same name
```

One picture goes with one prompt file. They share the same festival folder and the same file name:

```
images/xmas/04-rainbow-penguin.jpg
prompts/xmas/04-rainbow-penguin.md
```

Festival folders: `xmas` (Christmas), `new-year` (New Year), `lunar` (Lunar New Year), `mid-autumn` (Mid-Autumn Festival, 中秋節), and `other` (其他: any other occasion, such as a birthday or a wedding). A folder appears once it has cards; [index.md](index.md) shows which ones do.

## Finding a card

1. Read [index.md](index.md). It lists the festivals, and for each card its picture, its prompt, what it shows, who it suits and its default wish.
2. Open only the picture and the prompt file of the card you chose.

Cards are added and removed over time, and the AI4All master skill brings the changes. A card that is no longer in the index has been withdrawn.

Cards the user makes are not kept here, because an update removes whatever is not on AI4All's list. They have a folder of their own and the same kind of prompt: see `references/custom-cards.md`, one folder up.

## Using a pair

- **Picture:** the first frame of the video, aspect ratio 1:1.
- **Sound:** on. Every prompt asks for a spoken greeting, soft music and a few sound effects.
- **Prompt:** the text in the code block of the prompt file. Fill in the three placeholders. Leave the rest as it is, apart from the voice and the on-screen text described below.

The lines at the top of each prompt file give the card's details:

| Line | Meaning |
|---|---|
| `id`, `festival`, `image` | which card this is and where its picture is |
| `subject`, `suits` | what the picture shows, and who or what tone it suits |
| `greeting_said_by` | the character who speaks the greeting, or an unseen voice |
| `default_wish`, `default_greeting` | the wish written for this picture, and the full greeting with no name |
| `default_seconds` | the video length for the default greeting |
| `empty_area`, `empty_area_box`, `text_colour` | the part of the picture that stays empty, and the text colour that reads well there |

A few New Year cards have one more line, `numerals_in_picture: 2027`: the year is part of the picture. Use such a card only for that New Year.

## Filling in a prompt

| Placeholder | Replace it with |
|---|---|
| `{GREETING}` | the words to be spoken |
| `{SECONDS}` | the length of the video in whole seconds |
| `{NAME_NOTE}` | one sentence on how to say the name, or nothing |

### `{GREETING}`

```
[name，] opening greeting + wish
```

- The **opening greeting** belongs to the festival, for example 聖誕快樂！ for Christmas. `index.md` gives it for each festival. Under `other` there is none of its own: it is the greeting the user writes (祝賀語), or nothing.
- The **wish** is the card's `default_wish`. A **custom message** takes its place.
- The **name** is optional. With no name, the greeting starts at the opening greeting.
- If the custom message already names the festival, leave out the opening greeting. If it already has the name, do not add the name again.
- Write it in spoken Cantonese, in Traditional Chinese characters.

### `{SECONDS}`

Count the syllables of the greeting: one for each Chinese character, and about one for every three letters of an English word. The length is 4 seconds plus one second for every 4.5 syllables, rounded up, and never less than 8. A greeting that needs more than 15 seconds is too long for a card, so shorten the message.

### `{NAME_NOTE}`

- No name: remove the placeholder.
- A Chinese name: `The name 「陳生」 is said clearly.`
- An English name: `"May" is an English name, said the English way.`

### The voice

In some cards a character in the picture says the greeting. In the others nobody in the picture can speak, so an unseen voice says it. That voice is a woman's by default: change the VOICE line to suit the sender, for example to "a warm, gentle man's voice".

### On-screen text

As written, the prompts keep the picture free of text. To show the festival greeting, which the user can switch off, replace the `NO ON-SCREEN TEXT` paragraph as `references/dashboard.md`, "Making a video", says. `empty_area` is the place for it, and `empty_area_box` gives the same place as `[x, y, width, height]`, in fractions of the frame from the top left. A prompt with a paragraph `NUMERALS IN THE PICTURE` keeps that paragraph, with or without text on screen. Video tools often misspell names and Chinese characters, so keep the text short and check every take.

## Example

Card `xmas/04-rainbow-penguin` for May, with the custom message 「恭喜你鋼琴考試合格，爸爸好叻你！」:

- `{GREETING}` = May，聖誕快樂！恭喜你鋼琴考試合格，爸爸好叻你！
- `{SECONDS}` = 9
- `{NAME_NOTE}` = "May" is an English name, said the English way.

```
SYNOPSIS: A sweet storybook Christmas greeting: a shy penguin pulls a little Christmas tree on a sledge and stops to greet the viewer.

1 shot, 9 seconds, one continuous take, no cuts, real time.

FIRST FRAME: the attached picture is the first frame, exactly as it is. The whole video keeps its look: a soft storybook watercolour with loose washes and fine pencil texture. Same characters, colours and framing from start to end; nothing becomes photoreal and nothing new enters the picture.

NO ON-SCREEN TEXT: no letters, words, numbers, subtitles, captions or logos at any time. The upper right stays empty background.

CAMERA: Locked off, no pan, no zoom.

ACTION, in order:
1. The penguin takes two waddling steps, pulling the sledge, then stops. The lights on the little tree twinkle.
2. The penguin looks at the viewer, lifts one flipper in a small wave and speaks, its cheeks pink and the bobble on its hat wobbling.
3. It gives a little bow and a shy smile, and the star on the tree glints. The picture then holds still for the last second.

THE GREETING: After about one second, the penguin looks at the viewer and says, in its own voice and from its own mouth, in natural Hong Kong Cantonese:
「May，聖誕快樂！恭喜你鋼琴考試合格，爸爸好叻你！」
These are the only words spoken, said once, word for word. No other voices, no added words, never Mandarin. "May" is an English name, said the English way.

VOICE: a small, sweet, slightly shy voice, like a young child. Every word is clear, at a natural, relaxed pace.

SOUND: Soft crunch of steps in the snow, tiny sparkle chimes and a gentle music-box melody. The music stays low under the voice and ends softly on the last second.
```
