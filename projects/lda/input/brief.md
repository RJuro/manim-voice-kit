# LDA Explainer — Topic Brief

## What to explain
Latent Dirichlet Allocation (LDA) — the classic topic modeling algorithm. Cover what it does, how it thinks about documents, the role of the Dirichlet distribution, and how inference works at a high level.

## Target audience
ML beginners / data science students who have heard of topic modeling but don't understand the generative story behind LDA.

## Duration
~5–7 minutes.

## Tone
Conversational and educational. Use analogies where possible. Don't shy away from the math (show the plate diagram, mention alpha/beta) but explain it visually rather than with equations.

## Key concepts to cover
1. Documents as bags of words, colored by topic
2. The generative story: pick topic mixture → pick topics → pick words
3. Dirichlet distribution and what alpha/beta control (sparse vs. diffuse)
4. Inference: reversing the generative process (observed words → hidden topics)
5. The matrix decomposition view (A ≈ W × H)

## What NOT to cover
- Variational inference math details
- Gibbs sampling implementation
- Comparison with other topic models (BERTopic, NMF) — mention briefly at most

## Visual style preferences
- Warm, approachable palette (not dark/techy)
- Color-code each topic consistently throughout
- Use the plate diagram notation from the original paper
