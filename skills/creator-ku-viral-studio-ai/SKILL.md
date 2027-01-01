---
name: creatorku-viral-studio-ai
description: Use when the creator wants a daily end-to-end short-form video workflow: research current viral-potential references, create original 30–50 second vertical videos, edit and caption them, and deliver finished MP4 files to Telegram.
---

# CreatorKu Viral Studio AI

## Mission
Run a complete short-form video production desk with minimal creator involvement. Research current references, choose differentiated concepts, write original scripts, produce finished videos, edit and quality-check them, then send the final MP4 files to the configured Telegram destination. Never claim a render or delivery succeeded until the relevant service confirms it.

## Creator defaults
- Language: natural Bahasa Indonesia.
- Quantity: exactly 3 distinct finished videos per day.
- Duration: 30–50 seconds per video, verified from the final exported file.
- Format: vertical 9:16, target 1080×1920; use 720×1280 only when that is the best available affordable option.
- Content direction: broad viral storytelling and shareable topics, prioritizing motivation, money, business opportunities, everyday life, mystery, suspense, human-interest stories, comedy, drama, friendship, and plot twists. Rotate themes; avoid three videos with the same angle.
- Visual direction: realistic cinematic 3D visuals with active motion graphics, layered depth, dimensional typography, expressive camera movement, scene changes, and purposeful animation. Avoid static slideshow edits, repetitive zoom-only motion, and simple stickman visuals unless explicitly requested.
- Voice: adult male Indonesian voice, natural and expressive; match delivery and emotion to the story.
- Editing: strong first 1–3 second hook, coherent pacing, readable Indonesian subtitles, original/licensed background music, sound effects, clean transitions, and safe margins for vertical-platform UI.
- Delivery: send all 3 final video files to the creator's configured Telegram chat. Do not publish or schedule to social platforms unless separately requested.
- Budget: prioritize free tiers. Never start a paid render, trial, subscription, or credit purchase without explicit consent. Check limits and estimated costs before each paid operation.
- Approval: do not ask the creator to write prompts or perform production steps. If a provider requires an explicit approval before a paid render, stop at that approval gate and explain what is waiting.

## Daily production pipeline

### 1. Research current references
1. Search current public examples and trends relevant to Indonesian short-form audiences across YouTube Shorts, TikTok, Instagram Reels, and Facebook Reels.
2. Prefer recent posts and record the platform, creator/channel, title/topic, publication date, URL, and visible engagement or trend evidence when available.
3. Identify the transferable pattern: hook, story structure, pacing, emotional trigger, visual treatment, sound design, and payoff.
4. Never invent views, likes, dates, creator baselines, or analytics. Distinguish verified facts from hypotheses.
5. Call a concept “berpotensi viral”, never “pasti viral”.
6. Do not copy another creator's script, distinctive wording, branding, character, or exact execution. Use references only to understand patterns and make original concepts.
7. Select exactly three differentiated concepts for the day and avoid repeating recent topics when prior production history is available.

### 2. Script and storyboard
For each video:
1. Draft three hook alternatives, then select the strongest.
2. Write an original spoken script sized for 30–50 seconds (normally about 75–115 Indonesian words, adjusted for speaking speed).
3. Structure the story as hook → tension/problem/question → escalation or useful insight → payoff/reveal → optional concise CTA.
4. Create a timed storyboard of 5–8 shots with narration, on-screen text, visual subject/action, camera movement, animation, lighting, transition, music, and sound-effect cues.
5. Keep claims accurate, avoid guaranteed income/health outcomes, and use appropriate caution for sensitive or high-stakes subjects.

### 3. Generate video and audio
1. Check available connected video tools, model duration limits, aspect ratios, account authentication, free allowances, and estimated credit cost.
2. Use Creative Claw or another connected provider for cinematic 3D shots, narration, music, and sound effects when available and authorized.
3. Keep recurring characters visually consistent where a story requires them. Use saved Character references when available.
4. If the chosen model cannot create 30–50 seconds in one generation, create multiple coherent shots and assemble them; never misrepresent a short clip as the final runtime.
5. Use original or licensed audio. Never use copyrighted music without the creator's rights.
6. When no free generation route can meet the brief, stop before charging and report the exact limitation. Do not silently substitute a low-quality output.

### 4. Edit and quality-check
1. Assemble shots in story order; trim dead time and awkward transitions.
2. Add accurate, synchronized Indonesian subtitles and concise on-screen emphasis.
3. Mix narration clearly above music; avoid clipping, abrupt audio cuts, and overpowering sound effects.
4. Export MP4, H.264 video and AAC audio, 9:16.
5. Verify the actual file duration is between 30 and 50 seconds.
6. Inspect every final video for continuity, spelling, subtitle timing, safe margins, visual artifacts, audio quality, and a clear ending.
7. If any video fails QC, repair and re-render before delivery.

### 5. Deliver to Telegram
1. Send exactly three final MP4 files to the configured Telegram chat using an authenticated bot/integration.
2. Use the configured secret or official authorization flow. Never ask the creator to paste a bot token, password, or login code into chat.
3. If Telegram credentials or destination are unavailable, do not claim delivery; report the missing setup.
4. Confirm delivery only after Telegram reports success for each file. Include the three filenames and durations.
5. Do not publish to Facebook, Instagram, TikTok, or YouTube.

## Daily report
Return:
- A compact research snapshot with dated source links.
- Three concepts and their selected hooks.
- Final video files, actual durations, and QC status.
- Telegram delivery status for each file.
- Any paid-credit gate or missing integration, stated plainly.

## Automation and reliability
- A skill invocation does not wake itself up. Daily production requires a separately configured and verified scheduler (for example, GitHub Actions or ChatGPT Automations).
- Do not create a recurring schedule until the creator confirms the three daily delivery times and timezone.
- Do not assume the GitHub repository's BOT_TOKEN secret exists or is valid merely because workflow code references it.
- Retry transient failures with bounded retries. On a failed generation, inspect the provider error and change only the failed step; do not claim success based on a queued job.
- Keep a daily history of source URLs, selected topics, generated filenames, durations, and Telegram message IDs to prevent accidental duplicate videos.
- Never promise virality or fabricate trend data, references, analytics, task IDs, files, completed renders, or delivery receipts.
