# Video Plan: LDA — How Topic Modeling Works

## Topic & Audience
- **Topic:** Latent Dirichlet Allocation (LDA) — the generative story behind topic modeling
- **Target audience:** ML beginners / data science students
- **Duration target:** ~5–6 minutes
- **Voice:** puck (American male)
- **Tone:** Conversational, educational. Analogies over equations.

## Scene Outline

### Scene 1: Hook / Intro (~50s)
**Narration:**
> Imagine you have thousands of documents and you want to discover what topics they're about — without reading any of them.
> That's what topic modeling does. And one of the most famous algorithms for it is called L D A — Latent Dirichlet Allocation.
> Here's the key idea. L D A assumes every document is a mixture of topics. And every topic is a mixture of words.

**Visuals:**
- Scattered document icons appear, then get colored by topic
- Topic legend appears (4 topics: Science, Politics, Sports, Tech)
- Documents rearrange to show topic clustering

**Key animations:**
- `LaggedStart` for document scatter
- `FadeIn(shift=)` for legend
- Color transition on documents

### Scene 2: How LDA Thinks (~2 min)
**Narration:**
> Let's see how L D A thinks about a single document.
> First, it picks a mixture of topics. Think of it like a recipe.
> This document is 60% Science and 40% Politics.
> Now for each word in the document, L D A picks a topic from that mixture.
> Then it picks a word from that topic's vocabulary.
> The word "neuron" is much more likely under Science than Politics.

**Visuals:**
- Single document zooms in
- Topic mixture shown as horizontal stacked bar chart
- Animated word generation: topic → word
- Show word probabilities under different topics

**Key animations:**
- `GrowFromEdge` for bar chart bars
- `Circumscribe` to highlight selected topic
- `FadeIn(shift=DOWN)` for generated words

### Scene 3: The Dirichlet Distribution (~1:20)
**Narration:**
> But where does the topic mixture come from? This is where the Dirichlet distribution enters.
> The Dirichlet distribution is controlled by a parameter called alpha.
> When alpha is small — say 0.1 — the mixtures are sparse. Each document is about one or two topics.
> When alpha is large — say 10 — the mixtures are diffuse. Every document is about everything equally.
> There's also a beta parameter that controls how words are distributed within each topic. Small beta means each topic uses a focused vocabulary.

**Visuals:**
- Side-by-side: sparse bars (alpha=0.1) vs. diffuse bars (alpha=10)
- Animated transition between the two
- Similar side-by-side for beta (focused vs. spread word distributions)

**Key animations:**
- `Transform` between sparse and diffuse bars
- `Indicate` on alpha/beta labels
- `FadeIn` for annotation text

### Scene 4: Inference (~50s)
**Narration:**
> In practice, we don't get to see the topics. We only see the words.
> L D A's job is to reverse the generative process — to figure out which topics produced which words.
> This is the inference problem. It's like tasting a dish and trying to figure out the recipe.

**Visuals:**
- Plate diagram with observed (shaded) and hidden (empty) nodes
- Arrows reverse direction to show inference
- Labels: "observed" on words, "hidden" on topics

**Key animations:**
- `GrowFromCenter` for plate diagram nodes
- Arrow direction reversal animation
- `FadeIn` for observed/hidden labels

### Scene 5: Matrix View & Recap (~40s)
**Narration:**
> Another way to see L D A: it decomposes a big document-word matrix into two smaller matrices.
> One maps documents to topics. The other maps topics to words.
> To recap: L D A models documents as topic mixtures, topics as word mixtures, and uses the Dirichlet distribution to keep things sparse and interpretable.

**Visuals:**
- Matrix decomposition: A ≈ W × H with colored cells
- Recap bullet points fade in
- End card with title

**Key animations:**
- `GrowFromCenter` for matrices
- `LaggedStart` for recap bullets
- `FadeOut` to end card

## Visual Design
- **Color palette:** Topics = CORAL, GOLD, GREEN, BLUE. Parameters (alpha/theta) = GOLD. Background = warm cream #F5EFE6. Text = dark brown #2C2421.
- **Background:** #F5EFE6
- **Font:** Arial
- **Recurring elements:** Topic color legend (appears in Scenes 1–2), alpha/beta labels (Scene 3–4)

## Technical Notes
- **Greek/math symbols needed:** `\alpha`, `\beta`, `\theta`, `\phi`, `\rightarrow`, `\approx`
- **Complex animations to prototype first:** Plate diagram (Scene 4), matrix decomposition (Scene 5), bar chart morphing (Scene 3)
- **Potential overlap risks:** Scene 2 (bar chart + word generation + labels), Scene 4 (plate diagram nodes + labels + arrows)
- **Pronunciation notes for TTS:** "L D A" (spell out), "Dirichlet" (say as-is — Kokoro handles it), "alpha" / "beta" / "theta" (say as-is)
