# AI clip workflow

How I use Claude Code to find good moments in long videos, turn them into vertical clips, and post them to paid clipping campaigns.

**Read this first: I have just started.** I posted my first clips on 28 December 2026. When I wrote this on 29 December, all my submissions were still waiting for review and I had earned $0. This shows how the work is done. It does not promise income.

## Start here

1. [STEPS.md](STEPS.md): the whole job, from finding a campaign to submitting the clip, and who does what.
2. [PROMPTS.md](PROMPTS.md): the prompts I use.
3. [CAMPAIGN.template.md](CAMPAIGN.template.md): one sheet per campaign, so no rule is forgotten.

To get everything: green **Code** button, then **Download ZIP**.

## What it costs

- The scripts, ffmpeg and the speech model are free and run on your computer.
- Claude Code needs a paid Claude plan or API credit. You can also run the scripts yourself without it.

## The workflow

1. **Pick a subject.** `python category_ranking.py` shows which kinds of Shorts get the most views per day.
2. **Pick a campaign.** Sites such as Content Rewards list brands and creators who pay per 1,000 views. Compare about four.
3. **Read all the rules** before you make anything.
4. **Get the footage** from the campaign itself, and put it in `source/`.
5. **Find the moments.** `overview.py` shows a long video as one picture. `words.py` writes down everything that is said.
6. **Make the clip** with `make_clip.py`.
7. **Watch the whole clip** and check every fact.
8. **Post it** with the paid promotion label switched on.
9. **Submit the link** to the campaign, on time.
10. **After two weeks, compare** views divided by days online. Do more of what works.

## Set up

You need [Python](https://www.python.org/downloads/) 3.9 or newer and [ffmpeg](https://ffmpeg.org/download.html). For `words.py`, also run:

```
pip install faster-whisper
```

The first time you run `words.py`, it downloads the speech model. After that it works offline.

With Claude Code, open this folder and say: *"Read CLAUDE.md and help me make my first clip."*

## Make a clip

```
python overview.py source/interview.mp4 0 120
python words.py source/interview.mp4 --start 0 --end 120
python make_clip.py examples/interview.json
```

Copy a file from `examples/` and change it:

| Setting | Meaning |
|---|---|
| `video`, `out` | The original video, and where to save the clip |
| `logo` | The campaign's logo or watermark, or `null` |
| `words` | The file made by `words.py`. Leave it out for no captions |
| `hook`, `hook_seconds` | The first text, and how long it stays. `\n` starts a new line |
| `segments` | The parts to use, in seconds of the original video. `x` places the crop: 0 left, 0.5 middle, 1 right |
| `panels` | The texts after the hook. `at` is in seconds of the finished clip. Up to 3 lines, in `white`, `gold` or `grey` |
| `fps`, `background`, `font` | Optional |

The clip is 1080 x 1920 and stays under 10 MB:

| Part | Height | What goes there |
|---|---|---|
| Top | 0 to 260 | Logo |
| Middle | 260 to 1300 | Video and captions |
| Bottom | 1300 to 1600 | Hook, then facts |
| Last part | 1600 to 1920 | Empty, because the apps put their buttons there |

## What makes a better clip

- The first second shows action or a surprise. No slow start.
- Give a reason to keep watching, then an ending that pays off.
- Use the panel to add something: who is speaking, a number, some background. Instagram says that captions, a border or a watermark alone do not make a reel original.
- Never cut words so that the meaning changes.
- Fewer good clips beat many weak ones.

## Before you join a campaign

- Does something happen on screen in the footage?
- How much money is left, and what is the smallest payout? Some need thousands of views before they pay anything.
- Do they accept your platform, your country and a new account?
- Do only views from some countries count?
- Stop if they do not want you to label the video as paid.

## Before you post

- Right channel, title, description, mentions, hashtags and tags.
- Paid promotion: **yes**. Use the words the campaign asks for, such as `#ad`.
- Use only footage and music you are allowed to use.
- Submit quickly. Some campaigns give you only 30 minutes.
- New YouTube channels have a daily upload limit. Mine stopped after 10 uploads, and the limit seemed to be shared by all my channels.
- Do not delete a clip while a campaign still counts it.

## Good to know

- `category_ranking.py` reads two public pages, from [Veedio](https://www.veedio.co/data/best-youtube-shorts-niches) and [Returbe](https://returbe.com/blog/best-youtube-shorts-niches). Once a week is enough. Their numbers come from Shorts that already do well, so do not expect them on a new channel.
- This project is not connected to Content Rewards, YouTube, Instagram or Anthropic.
- The code is under the MIT license. The license covers the code only, not the videos you use.
