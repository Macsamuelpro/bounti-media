# TO EDIT: batch of 2026-12-04 (status: NEEDS EDIT)

Ten zips from Mac, renamed by the UGC script each one matches. Every clip is 8 s, 720x1280, 24 fps, with audio.
Clip order inside a zip = sort by the number after the underscore in the file name (generation order), same as ugc_ingest.py.
The script each video follows is in `scripts/UGCnn.md`: Omni prompts with the spoken lines, plus the editor's reference
(hook text, inserts, sound effects). Captions must follow what is actually said in the audio (transcribe it), using the script only as a check.

Expected output: at least 12 finished videos (11 identified below + at least 1 from the unidentified zip).

| Zip | Video(s) | Clips | Notes | Status |
|---|---|---|---|---|
| UGC16_Myth-Busting_Jay.zip | UGC16 | 6 | Omni burned the word "celebrity" into clip 5; cover or crop it | DONE (video/ugc/batch3/final) |
| UGC17_GRWM_Maya.zip | UGC17 | 6 | | DONE (video/ugc/batch3/final) |
| UGC18_Mini-Documentary_Toby.zip | UGC18 | 5 | | DONE (video/ugc/batch3/final) |
| UGC19_Before-vs-After_Leo.zip | UGC19 | 7 | clips 6 and 7 are silent BEFORE/AFTER b-roll | DONE (video/ugc/batch3/final) |
| UGC20_Unfiltered-Review_Tasha.zip | UGC20 | 6 | | DONE (video/ugc/batch3/final) |
| UGC21_Opportunity-Breakdown_Hailey.zip | UGC21 | 6 | engagement-bounty platform note in the script applies | DONE (video/ugc/batch3/final) |
| UGC22_Social-Media-Economy_Jay.zip | UGC22 | 5 | | DONE (video/ugc/batch3/final) |
| UGC23+UGC24_Withdraw-and-Cash-Out_Daniel.zip | UGC23 and UGC24 (TWO videos) | 11 | see split below | DONE (video/ugc/batch3/final). Withdrawal screens recorded on the newest build in a local test setup with a test balance, no real money |
| UGC25B_Youre-Broke_American.zip | UGC25B | 6 | | DONE (video/ugc/batch3/final) |
| UGC-UNIDENTIFIED_Kitchen-Woman_12-clips.zip | unknown, likely 2 to 3 videos | 12 | see below | DONE: UGCK1, UGCK2, UGCK3 (video/ugc/batch3/final) |

## Split: UGC23+UGC24 (Daniel)
- UGC23 Withdraw With Me (standing, loft): clips 1 to 5
  136259608_1795564119251896, 700398565_1795564346786307, 980346275_1795564614107344, 385408880_1795564854704000, 412209352_1795565147889522
- UGC24 Cash Out (sofa by the window): clips 6 to 11
  111595740_1795565580507863, 304354809_1795565902814765, 470135075_1795566166710253, 138024244_1795566391783198, 868529548_1795566543267732, 80735847_1795566690896191
- Both need REAL wallet/withdrawal screen recordings; never fake a balance or a success status.

## Unidentified: Kitchen woman, 12 clips
Same woman (long dark wavy hair, round glasses, brown cami, grey shorts) in a white kitchen, holding a phone in many clips.
Not matched to a script yet. Visual grouping suggests three sets of 4:
- clips 1 to 4 standing in the kitchen: 830538682, 993129876, 357047289, 154540480
- clips 5 to 8 sitting on a stool: 786810634, 809280251, 221364481, 74041144
- clips 9 to 12 leaning on the counter: 615659166, 685379102, 999550777, 535705736
Transcribe all 12 first, then decide how many videos they make and which script/style they follow. Ask Mac if unclear.

**Identified 2026-12-04 by transcript: three videos, one per visual set.**
- UGCK1 Found Something Interesting (clips 1-4, standing): "I think I've finally found something interesting on the internet... They're called bounties." Hunter. Style: chat bubbles + link card.
- UGCK2 Always On Your Phone (clips 5-8, stool): "It's actually funny how much time we spend on the internet... That's why Bounti caught my attention." Hunter. Style: side-by-side duet.
- UGCK3 Views vs Real Actions (clips 9-12, counter): "Your advert reached 100,000 people, but how many actually downloaded your app?... Businesses can pay for defined actions, not just exposure." Partner. Style: black-and-white problem, colour at the turn, partners end card.

## Rules that apply (from the scripts and Mac)
- No earnings figures, no fake testimonials, no faked app screens; real Bounti screen recordings only.
- Captions never cover faces. Post captions must not mention money (TikTok rule).
- Every post carries the AI-generated label and the ad label.
- No file over 50 MB in this repo. When a video is done, move its zip out of to-edit/ (or mark it DONE in the table).

## Paused 2026-12-09 (Mac's order of 9 Dec 00:07: all work pauses until the build lane's fixes are out)
- UGC batch 3: complete, every row above DONE.
- Pre-sign-up social videos: all five rendered and pushed to videos/presign/ (H-B, H-C, H-D, P-A, P-B). The amounts question is still open.
- Not started: item 13, the paper and flip-book story videos. The first step is to try Blender headless, then send Mac one sample before making more.
- Old prototype inserts (wallet 48.5, +15/+25/+60): still waiting on Mac to say re-record or keep.
