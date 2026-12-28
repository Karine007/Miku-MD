# Shorts playbook (from the channel's own analytics)

The channel's Shorts stall at 1,300–2,000 views because:
- about 4 in 10 viewers swipe away at the start (only 60% stay to watch)
- 80–112 s Shorts are only watched about 60% of the way through
- 15,376 new viewers but only 217 returning viewers in 90 days

Every new video follows these rules:

1. **Hook in the first 2 seconds.** Open on the most dramatic picture, with a big question on screen from frame 0, e.g. "8 MILLION 🎈 to lift ONE house?!". No intro, no slow build-up. Goal: more than 70% stay to watch.
2. **45–60 seconds, no filler.** About 4 spoken words per second, no pauses between steps, cut any line that doesn't add a new fact or a laugh.
3. **A specific title that gives a reason to care.** Use a number or a surprise, plus 1–2 emoji. Bad: "how to build a toilet". Good: "This ship launches a 30-ton jet in 2 seconds 🚀✈️".
4. **Give viewers a reason to come back.** End with a "NEXT ▶" card teasing the next video, set a Related video in YouTube Studio, and pin a comment that links one of your related Shorts.
5. **Characters fully visible.** Run `tiktok-nation-series/qa.js` until it prints "QA CLEAN".

Tools:
- Hook and "NEXT" overlays: `node tiktok-nation-series/shorts_overlay.js hook.png end.png "<big line>" "<second line>" "<next video>"`, then overlay them on the finished video with ffmpeg (hook 0–2.4 s, end card in the last 2.3 s).
