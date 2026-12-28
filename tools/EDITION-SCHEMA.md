# edition.json

One file describes one edition of This Week in AI. `tools/build_edition.py`
turns it into the dated page. `tools/example-edition.json` is the 23 August
2026 edition in this form and is the reference for tone and length.

## Top level

| Key | Type | Rule |
|---|---|---|
| `date` | string | Publish date, `YYYY-MM-DD`. Names the page, the preview and the asset folder. |
| `display_date` | string | The same date as printed, `13 September 2026`. |
| `title` | string | The edition headline. Appears in the page title, the archive and the members area card. Under ten words. |
| `dek` | string | One sentence for the archive card and the link preview. Under 30 words. |
| `hero_alt` | string | Alt text for the hero image. |
| `greeting` | string, optional | Bold first line of the opening card. Default `Happy Sunday.` From 25 Oct 2026. |
| `opener` | list of strings | From 25 Oct 2026: two or three sentences, under 80 words, in the opening card, opening on the same line as the `whatsapp` message (without "Hi everyone"), as a paragraph of its own, then how it happened (James, 28 Dec 2026). The card then lists every headline as numbered contents. |
| `index` | list of `{label, line}` | One entry per section present, in section order. `line` is under 16 words, lower-case start. |
| `sections` | list of section objects | In the fixed order below. |
| `signoff` | list of strings | Two to four short paragraphs. The last one is a plain farewell. |
| `whatsapp` | string | The message James pastes into the WhatsApp broadcast above the link. Two short paragraphs with a blank line between, no link in it, in the shape James approved on 28 Dec 2026 after he said the old one lacked personality. Paragraph one: "Hi everyone, " and then the strangest true thing in the edition, in the same sentence, under 20 words, because it is all a phone notification shows ("Hi everyone, one of my clients now teaches courses without opening their mouth."). Never open by announcing the newsletter ("here's the latest This Week in AI"). Paragraph two, under 40 words: how it happened in a sentence or two with one number, then one short line from James ("I've heard it. It's them."), only when the source shows he saw, heard or did it. No second story, no weekend greeting, no reading time. Not rendered on the page; the publish run emails it with the link. |

## Sections

Fixed order. The Newsline, Tool of the Week, Prompt of the Week and The
Magnum are required. Looking Sideways, The Win and The Odd One are optional
and are dropped from the page and the index when absent.

Every section has `label`, `headline` and `paragraphs` (a list of strings,
one sentence or two per paragraph, the way the reference edition reads).

Since 25 October 2026 every section also carries a `brief` under its
picture: `{"why": "why it matters", "do": "what to do", "take": "James's
verdict"}`, each under 30 words. The headline is the "what it is", so there
is no `what` line and the check fails one. Required on The Newsline, Looking
Sideways, The Win and Tool of the Week, and written on Prompt of the Week and
The Magnum too. `take` is James's opinion in his voice, never an event. The
paragraphs add detail and never repeat the brief, capped at 130 words (The
Newsline, Looking Sideways, Tool of the Week), 280 (The Win) or 60 (Prompt of
the Week, The Odd One, The Magnum). Headlines are 12 words at most. The
opener is under 80 words and the sign-off two lines at most. The index is
still written for the archive and no longer shows on the page.

Since 15 November 2026 a story also carries `lead`: a list of one to three short paragraphs that say what happened, shown above the brief, so the reader knows the story before the lesson. The lead counts toward the detail cap, which is 170 words for The Newsline, Looking Sideways and Tool of the Week. A top-level `"special": true` marks an edition James shaped by hand: The Newsline may run to 450 words and the Sunday run publishes it unchanged.

Any story may carry `paste` (and optionally `paste_label`): a short line the
reader copies, rendered as a prompt box with a Copy button. Use it for a
heads-up, so the action costs two minutes.

| Label | Extra keys | What it is |
|---|---|---|
| `The Newsline` | `source` (required) | The one story that changes what a small business owner does. Rendered as the page's h1. |
| `Looking Sideways` | `source` (required) | Something from outside the AI news that shows where the tools are going. |
| `The Win` | `client: true` (since 1 November 2026), or `source` | Since 1 November 2026 a win from James's own client work, anonymised: no client, business, staff or town name, the trade or sector only, told in his voice ("one of my clients"), marked `"client": true` and carrying no source link. A researched story with a `source` still builds. Problem, what they did, what changed, the point. Never a composite, never "we". |
| `Tool of the Week` | `link: {url, text}` | One tool, what problem it solves, the price as quoted. `text` is `Name: url`. |
| `Prompt of the Week` | `prompt` (string, line breaks kept), `use` (list of strings, one instruction each) | A prompt any small business owner can paste, whatever their trade. Generic, never written for one named or example business; the reader's own details go in short [square bracket] fill-ins, three or four at most. |
| `The Odd One` | `source` (required) | Optional, before The Magnum. The strangest true AI story of the week in two or three short lines, ending on what to take from it. No brief, no picture needed. |
| `The Magnum` | `prompt` (string), `image_alt` (string), `take` (string), optional `video_prompt` (string) | The image prompt that made the Magnum image, and one or two lines on what to take from it. When the Magnum is a video made in two steps (a still, then a video model animating it), `video_prompt` carries the motion prompt verbatim, including its closing "Sound:" line (since 19 December 2026 every Magnum video has audio); the page then labels the two boxes "The image prompt" and "The video prompt". When the Magnum is a video, the builder takes a frame from it as the still shown before it plays (`video_poster`, set automatically; it needs ffmpeg, so `pip install imageio-ffmpeg` first). `--magnum-poster` overrides the frame with a chosen still. The check fails if the video has no poster. A how-to Magnum (first used 11 October 2026, a walkthrough of a tool with James's own video) leaves out `prompt` and `take` and carries `steps` (a list, rendered as a numbered How to use it list) and optionally `after` (paragraphs shown after the steps and before the video). Since 6 December 2026 The Magnum may also carry `link: {url, text}`, rendered as a plain link after the prompts, for when the Magnum is something live a reader can open, such as a working prototype built from one prompt. |

### Sources

Any section may carry an optional `source` object. It renders as a coral
mono link at the end of the section and, when `image` is given, as a
full-width image at the top of the section body with a small
"Image: publisher.com" credit under it. If the image fails to load it is
hidden, so a broken third-party link never shows a broken picture.

```json
"source": {
  "url": "https://openai.com/index/...",
  "text": "Read the original: OpenAI's announcement",
  "image": "https://... (optional, the article's own main image)",
  "image_alt": "... (required when image is given)"
}
```

| Key | Rule |
|---|---|
| `url` | Required. The original article. Starts with `https://`. |
| `text` | Required, not empty. `Read the original: <publisher>`, optionally with what it is. |
| `image` | Optional. The article's own main image, hotlinked, `https://`. Leave it out rather than guess. |
| `image_alt` | Required when `image` is given. Describes the picture. |

The Newsline, Looking Sideways and, since 25 October 2026, The Win must carry
a source (Looking Sideways only when it is present). Tool of the Week keeps
its existing `link` and carries no `source`. Prompt of the Week and The
Magnum carry none.

## Copy rules the checker enforces

`build_edition.py` fails the check, and the publisher refuses the page, on
any of these.

- No em dash anywhere. A comma, a full stop or a middot instead.
- No relative time in body copy: "this week", "last week", "yesterday",
  "earlier today", "previous issue", "prior edition". Say the date or say
  "this edition". Inside a prompt box the rule does not apply.
- Never the word "solid".
- Sections in the fixed order, the four required ones present.
- The Newsline carries a `source`, and so does Looking Sideways when present.
- From 25 October 2026: every story carries a `brief` and a picture, and The
  Win carries a `source`, or since 1 November 2026 is a client win marked `"client": true` with no source. Older editions keep the rules they were built under.
  Every `source` has an `https://` url and non-empty text; an `image` needs
  `image_alt`. The Win, Prompt of the Week and The Magnum carry none.

Since 1 November 2026 the page opens on a standing banner above the date,
`assets/standing/banner.jpg`, the same every edition. Since 15 November 2026 it
is a beach café table where a laptop works through a spreadsheet beside a
Magnum AI coffee cup while a seagull goes for the croissant, and the share
card uses the same scene. James asked for it because every newsletter has a
picture at the top. The builder adds it; nothing in `edition.json` sets it.
To change it, replace the file.

Any section except The Magnum may instead carry an illustration made for it
(first used 11 October 2026, on The Win): set `illustration_alt` in
`edition.json` and pass `--illustration "The Win=path/to/image.png"` to the
builder, which saves it to `assets/<date>/<label>-<date>.jpg`, sets
`illustration` and credits it "Illustration: Magnum AI". A section carries a
source image or an illustration, never both. Since 18 October 2026 an
illustration is a cartoon made in Higgsfield to the members area recipe
(`notes/image-style.md` in magnum-guides), never a drawn diagram. The same
flag also self-hosts a real picture from the story's own page, such as a
product screenshot, when the page has no usable `og:image`. Then set
`illustration_credit` to name where it came from, for example
"Image: DigUp on GitHub". Without it the credit reads "Illustration: Magnum
AI". Real pictures first, as James asked on 17 October and again on 1 November
2026: the article's own picture wherever it shows the story, self-hosted with
`--illustration` and credited "Image: <publisher>", and a cartoon only for
The Win and where the article has none. Since
25 October 2026 The Newsline, Looking Sideways, The Win and Tool of the Week
each need a picture, and the check fails without one.

## Rules the checker cannot enforce

- Australian English. Plain sentences. Short paragraphs. Talks to one
  business owner, not to a list.
- No hype, no newsletter cliches, no exclamation marks.
- Figures, prices and names exactly as the source gave them. If unsure,
  leave it out.
- Nothing a reader would need to have read an earlier edition to follow.
- Source names may appear only in the source line, never in body copy.
