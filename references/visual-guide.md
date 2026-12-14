# Visual conventions and tool recipes

Use the host's accessible theme where available. Otherwise use a white background, #202936 text, #526173 labels and strokes, pale fills, and restrained accents. Use #3568A8 for services, #247B78 for storage, #7563A5 for events, #64748B for external systems and #B44343 for failures. Repeat meaning in labels and shapes. Keep labels dark on pale surfaces. Confirm contrast in the actual host, including dark mode.

Keep a common reading direction and stable positions across related diagrams. Use plain verbs on edges. In structural maps use a solid arrow for a direct call, a dashed arrow labelled with the event for async delivery, and a labelled enclosure for ownership. Give static imports their own view and legend. In sequence diagrams preserve native return-arrow semantics. Keep body labels near 16 CSS pixels at display size. If labels shrink, split the view. Avoid gradients, glow, texture, decorative motion and redundant icons.

| Route | Author and retain | When unavailable |
|---|---|---|
| D2 | Group by domain, label protocols, save .d2 and SVG. Use stable IDs and human labels. | Mermaid flowchart |
| Mermaid | Use .mmd sequence, state or ER diagrams. Show alternate outcomes separately. Verify the host's supported syntax. | Numbered actor and action table |
| Graphviz | Generate DOT from verified edges. Cluster domains, filter a selected node's callers, preserve direction and link to a full edge list. | Filtered edge table |
| Excalidraw | Retain editable .excalidraw with restrained strokes, aligned shapes and numbered callouts. Export PNG or SVG. | D2 with numbered notes |
| Vega-Lite | Save .vl.json with approved aggregated data, units, dates, sample size and basis for comparisons. Render inline data with scripts/chart.mjs and keep a table beside the SVG. | Static table with units |
| Illustrastra | Retain the geometry script and labelled SVG. Show a scale or say schematic. | Labelled layer table |
| Visualize | Build a deterministic local HTML model with a keyboard-accessible input, prediction and reset. State assumptions. | Worked input and output trace |
| Isogram | Use the vector style, muted colours and one unit of work. Retain scene JS and HTML with a paused opening and numbered step sheet. | Mermaid sequence plus snapshots |
| Manim | Save Python source and captioned silent video. Trace a single example with stable variable names. Check TeX before using MathTex. | Static derivation with key frames |

## Worked example

A synthetic checkout spans orders, a broker and fulfilment. The overview asks “When is shipping scheduled?” A D2 overview shows the ownership boundary. A linked Mermaid trace shows the delay. Use a shared label such as OrderAccepted v2 in both. Keep descriptions short enough to read side by side with the figure.

~~~mermaid
sequenceDiagram
  participant O as Orders
  participant Q as Broker
  participant F as Fulfilment
  O->>Q: Publish OrderAccepted v2
  Q-->>O: Acknowledge receipt
  Q->>F: Deliver OrderAccepted v2
  F->>F: Schedule shipment
~~~

Text equivalent — Orders receives confirmation that the broker accepted the event. Fulfilment schedules shipping after delivery. The acknowledgement alone cannot tell a reader if shipping started.

For a real page, link the publish call and handler, record which broker guarantee was verified and explain what remains unknown. Ask “Where can I verify that a shipment was scheduled?” Link the answer to the handler and its test. Add an interactive delay control only if latency is part of the learning objective.
