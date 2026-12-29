# Instructions for Claude Code

Help the user make vertical clips from long videos for paid clipping campaigns. Read README.md for the settings and the clip layout, and STEPS.md for the whole job. The user may be a beginner: explain each step simply.

## Always ask first
- Before posting, submitting, joining a campaign, downloading or deleting.
- The user types passwords, phone numbers and codes. Never do that for them.
- Never save passwords, keys or personal details in this folder.

## Choosing
- Run `category_ranking.py` once a week and before choosing a campaign. Ignore seasonal rows and be careful with rows marked `*`.
- Compare about four campaigns: footage first, then money left, smallest payout, pay per 1,000 views and accepted platforms.
- Read the whole brief before making clips. Save its rules in a file. Stop if it bans paid promotion labels.
- Never promise the user income or views.

## Making a clip
1. Use only footage the campaign allows.
2. Run `overview.py` for the pictures and camera cuts, and `words.py` for the speech.
3. Pick moments that open on action or a surprise and end with a payoff. Tell the user why you chose them.
4. Copy a file from `examples/`, fill it in, and run `make_clip.py`.
5. Every fact in a panel needs a source you checked. Never cut speech so that its meaning changes. Leave out private matters, such as someone's illness.
6. Correct wrong words in the `.words.json` file.
7. Look at frames from the whole clip: first second, faces inside the crop, captions not on faces, text not cut off. Read the captions against what is said.

## Posting
- Title: short and true. Description: one sentence, then mentions, then about 3 hashtags. If the campaign gives a text, copy it word for word.
- Paid promotion label on, every time.
- Read everything back before publishing. Submit the link within the campaign's time limit.
- Never post the same clip on two channels.
