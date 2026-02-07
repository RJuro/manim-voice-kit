# Video Plan: Manim Voice Kit — Demo

## Topic & Audience
- **Topic:** What Manim Voice Kit is and how it works — the meta-demo
- **Target audience:** Developers and AI-tinkerers who use agentic coding tools
- **Duration target:** ~2 minutes
- **Voice:** Multiple — switches between English, Spanish, French, Italian, Mandarin, Japanese, and Portuguese voices
- **Tone:** Energetic, direct, slightly self-aware

## Scene Outline

### Scene 1: Hook (~20s)
**Voice: puck** (American male)
**Narration:**
> "What if you could make animated explainer videos just by describing what you want?"
> "No video editors. No timeline scrubbing. Just a topic brief and an AI coding agent."

**Visuals:**
- Title "Manim Voice Kit" fades in center, with subtitle "narrated animations, locally"
- Three icons in a row: text file, robot/agent, play button — input → agent → video

**Key animations:**
- `FadeIn(shift=UP)` for title
- `LaggedStart` for the three icons
- `Circumscribe` on "Voice Kit"

---

### Scene 2: The Workflow (~40s)
**Voice: heart** (American female — switch to show variety)
**Narration:**
> "Here's how it works. You describe your topic in a simple brief."
> "Your AI agent reads it, and generates a scene-by-scene plan."
> "Then it writes the animation code, using an audio-first pattern where speech drives every animation's timing."
> "You review screenshots, give feedback, and the agent iterates. Until it's right."

**Visuals:**
- Workflow steps building left to right:
  1. File icon → "Describe"
  2. Arrow → doc icon → "Plan"
  3. Arrow → code icon → "Build"
  4. Arrow → screen icon → "Review"
  5. Curved arrow back → "Iterate"
  6. Arrow → play icon → "Ship"
- Each step highlights as narration reaches it

**Key animations:**
- `GrowFromEdge(LEFT)` for each step
- `Indicate` on the active step
- `FadeIn(shift=RIGHT)` for arrows

---

### Scene 3: Audio-First Pattern (~25s)
**Voice: george** (British male — another switch)
**Narration:**
> "The secret sauce is the audio-first pattern."
> "Speech is generated first. Its exact duration then drives perfectly timed animations. No guessing. No manual sync."

**Visuals:**
- Simplified pseudo-code:
  ```
  voiceover("Your narration here")
    → duration = 3.2s
    → animate within 3.2s
  ```
- Audio waveform appears, then timeline bar snaps to match
- "= perfect sync" label

**Key animations:**
- `Write` for pseudo-code
- `GrowFromEdge(LEFT)` for waveform
- `Transform` waveform into timeline bar
- `FadeIn` for sync label

---

### Scene 4: Voice & Language Showcase (~35s)
**Voice: English carries the info, other languages are brief flavor samples**
**Narration:**
> (puck, English) "Choose from over fifty voices across nine languages."
> (dora, Spanish) "Hola, buenas tardes."
> (siwis, French) "Bonjour."
> (nicola, Italian) "Buongiorno."
> (xiaobei, Mandarin) "你好。"
> (gongitsune, Japanese) "こんにちは。"
> (pf_dora, Portuguese) "Olá, boa tarde."
> (puck, English) "All running locally on your machine. No cloud. No A P I keys. No subscriptions."

**Visuals:**
- Language cards in a grid: language name + voice name
- Cards: English, Spanish, French, Italian, Mandarin, Japanese, Portuguese
- Each card highlights/pulses when its language speaks
- "9 Languages / 50+ Voices / 100% Local" banner at the end

**Key animations:**
- `LaggedStart` for card grid
- `Indicate` on the active card per voice line
- `GrowFromCenter` for final banner

---

### Scene 5: Closer (~15s)
**Voice: puck** (back to default)
**Narration:**
> "Clone the repo. Describe your topic. Let your agent do the rest."
> "This video was made with Manim Voice Kit."

**Visuals:**
- Three-step recap icons: Clone → Describe → Create
- End card: "Manim Voice Kit" + GitHub URL
- Small "yes, really" text fades in under the last line

**Key animations:**
- `LaggedStart` for recap icons
- `FadeIn` for end card
- `FadeIn(shift=UP)` for "yes, really"

## Visual Design
- **Color palette:** CORAL = input/brand, GOLD = plan, GREEN = build, BLUE = review
- **Background:** #F5EFE6 (warm cream)
- **Font:** Arial
- **Recurring elements:** Workflow step icons from Scene 2

## Technical Notes
- **Voice switching:** Call `self.set_speech_service(KokoroService(voice=...))` between blocks. Language auto-detected from voice prefix.
- **Extra packages for CJK:** `uv add "misaki[zh]" "misaki[ja]"` for Mandarin and Japanese voices.
- **Complex animations to prototype first:** Workflow diagram build (Scene 2), waveform morph (Scene 3)
- **Potential overlap risks:** Scene 2 (6 steps), Scene 4 (7 language cards)
- **Pronunciation for TTS:** "A P I" (spell out), "Manim" (say as-is), "repo" (say as-is)
- **Non-English lines:** Keep them short (1 sentence). Each says something like "X language is also available" in its own language.
