# The whole job, step by step

What Claude does, and what stays with you. Claude Code can use your browser through the **Claude in Chrome** extension. Without it, do the browser steps yourself: everything else works the same.

| Step | Claude | You |
|---|---|---|
| 1. Find a campaign | Opens the campaign site, compares about four in a table | Pick one |
| 2. Join | Fills in nothing personal, asks you first | Say yes. Type passwords and codes yourself |
| 3. Read the rules | Writes them in a copy of `CAMPAIGN.template.md` | Read them once |
| 4. Download | Gets the footage the campaign provides, into `source/` | Say yes to the download |
| 5. Find the moments | Runs `words.py` and `overview.py`, then prompt 1 in `PROMPTS.md` | Choose, or let it choose |
| 6. Edit | Runs `make_clip.py`: cut, vertical, hook, captions | Watch the whole clip |
| 7. Post | Fills in title, description, tags and the paid promotion label | Say yes before it goes public |
| 8. Submit | Copies the link and submits it, within the time limit | Check that it says "submitted" |
| 9. Learn | Notes views per day for each clip | Decide what to make more of |

## Start with this

Open this folder in Claude Code and say:

> Read CLAUDE.md and STEPS.md. I am new to clipping. My channel is about [subject].
> Guide me from step 1. Ask me before you join, download, post or submit anything.

## Safety

- Check that the site allows help from an AI tool, and watch what it does in your browser.
- Never give Claude a password, a code or your bank details.
- Post from one place only, and never the same clip on two channels.
