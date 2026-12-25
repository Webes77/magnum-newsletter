# Draft 27 December 2026: assumptions and log

Window read: Saturday 19 to Friday 25 December 2026 (Gmail after:2026/12/19 before:2026/12/26). 15 threads, all opened and read in full. Not used: the DeepLearning.AI course promo.

## The Win
- Source: Fireflies 01MAAYB10RK3D7MVHQFE5CATA4 (21 Dec 2026 Gold Coast time), 09:00 to 11:28. Backed by 01M9F8E5CPSRP31196F358G6GP (10 Dec: stock American voice, last slide cutting in early) and 01M9F9NM6MPF7QQ9K6M8FT0M8B (10 Dec: slides and script made in Claude, voice in ElevenLabs).
- Consent: at 10:26 to 10:54 James asked to use it as a newsletter case, "I won't specifically say your business", and the client agreed.
- Two weeks to about eight minutes: the client's own answer. 50 done, 50 to go is written as "about a hundred on the list" and "about half". "Close to four years" is arithmetic: 100 courses at two weeks each. The client said about 98% was interpreted correctly; written as "nearly all".
- Left out: name, business, what they teach, where they live and other plans. The cartoon is deliberately a woman so nobody reads it as a likeness.
- "Eight minutes" is the client's time to make one course. The transcript does not say whether checking is included, so the page says they still watch every video.
- Also read: 01MA3044BQ6BVPJ8D7KQT10EYP (18 Dec) (quotes down from days or weeks to about an hour, 21:21 to 21:57). A strong Win for a later edition; that client last ran 1 November. 01M8T47NK5FENW4VNK55EHEV07 (2 Dec) is work in progress, not a Win.
- Fewer than ten transcripts were read because a consented, finished result was found early. Win bank entries were not used: 01M6MW0ZKYAGNNV2JQXH8WWPS9 ran on 29 November, and 01M1J5JGSK8RMXT1V0RAR9PX2A has no finished result.
- Add 01MAAYB10RK3D7MVHQFE5CATA4 to Used in ROUTINE.md when this goes live (this run never pushes to main).

## Choices made
- Newsline: ChatGPT live video, 18 Dec 2026, OpenAI's own page and help centre. OpenAI lists no excluded country; the help centre says options may depend on region, so the page says "names no country it leaves out". No Plus price given.
- Looking Sideways: Harvard Medical School, 24 Dec 2026 (study in Science). The page was read through WebFetch; plain curl gets a bot check. Its only picture is a stock photo, so it has a cartoon.
- Tool: ElevenLabs voice cloning. Prices from its pricing page on 26 Dec: Starter US$6 (US$1 first month), Creator US$22 (US$11 first month), excluding tax. ElevenLabs Reception was the tool on 20 September, a different product and more than eight editions ago.
- Odd One: OpenAI's report "A Sonnet for Another Machine". 17 agents, first proposal 16:15 on 18 December, seven more within four minutes, wedding about 10 pm Pacific, held inside a game.
- Vendor spread: OpenAI is the subject of two sections (Newsline, Odd One). ElevenLabs one. The Win uses Claude and ElevenLabs.
- Prompt ties to The Win. It differs from 29 November's document interview: the output is a script, slides, worksheet and quiz. Reviewed against prompt-review-standards.md.
- Magnum: animal point-of-view video, shared in Superhuman on 23 December (a squirrel's view, plus a running back's view on 21 December). A search found no wider December coverage of the trend. All made on fal: openai/gpt-image-2.6/flare/text-to-image, then bytedance/seedance-2.5/us/image-to-video, 8 s, 720p. H.264 (avc1) with AAC sound checked; the spoken line was transcribed as "Oi, my chips". Seedance 2.6 and Kling 4.5 Preview are newer, but the standing note names the endpoints to use.
- Pictures: two cartoons (Looking Sideways, The Win) and two real ones (OpenAI launch image, ElevenLabs product screen placed on navy because the original is transparent).

## Step 1B: what the big newsletters do
Read this week: Superhuman and Evolving AI. The Rundown did not arrive in the window.
1. Open on the most striking true detail. Evolving AI: "An OpenAI employee asked a team of AI agents to make computer chips run faster and ended up getting invited to their wedding."
2. Headlines are subject, verb, result. "Harvard Exposes AI's Medical Advice Problem".
3. First sentence says who did what. "OpenAI has upgraded ChatGPT for Financial Services with GPT-6.3 Astra".
4. Short sign-off, no pitch. "See you tomorrow, The Evolving AI team".
Difference kept: they lead on industry news; we lead on a person like the reader.

## First screen: versions judged
Title: (1) "AI learned their voice, and does the talking" (2) "Four years of videos, done over a few weeks" (time not in the transcript) (3) "Two weeks of work, now done in eight minutes". Kept 3.
Opener: (1) four-year backlog first (2) the American voice first (3) two weeks to eight minutes, then the voice. Kept 3.
WhatsApp: (1) ChatGPT camera (2) the hundred-video list (3) two weeks to eight minutes in their own voice. Kept 3.

## Hard edit
One round. The Win, Magnum, sections, writing and desire passed. Line faults were fixed: "typing" contradicted the story, Go is a paid plan without the camera, the Odd One's facts were loose, two overclaims softened. The fixes were not sent back for a second round.

## Stories read and not run
Claude Opus 5.6 and Sonnet 5.6, GPT-Ada and Voyager, Kimi (model releases). The declaude boycott, Altman and Anthropic slowdown calls, METR report, Claude Conjectures dispute, chip export bill, Iran drones, SSI (no Monday action). US banks making customers liable for AI agents (US only). Claude Quick Write (dictation ran 8 November). ChatGPT for Marketing plugin, Persistent mode, Figure's 400 dishwasher robots (a good Looking Sideways spare).

## Build command
python3 tools/build_edition.py --edition build/2026-12-27/edition.json --magnum-video build/2026-12-27/the-magnum.mp4 --magnum-poster build/2026-12-27/the-magnum-still.png --illustration "The Newsline=build/2026-12-27/the-newsline.jpg" --illustration "Looking Sideways=build/2026-12-27/looking-sideways.jpg" --illustration "The Win=build/2026-12-27/the-win.jpg" --illustration "Tool of the Week=build/2026-12-27/tool-of-the-week.jpg" --repo /home/user/magnum-newsletter --check

Client names are kept out of this file on purpose: the repository is public. Only the transcript ids identify the sessions.
