# Visual conventions and tool recipes

Use the host's accessible theme where available. Otherwise use a white background, #202936 text, #526173 labels and strokes, pale fills, and restrained accents. Use #3568A8 for services, #247B78 for storage, #7563A5 for events, #64748B for external systems and #B44343 for failures. Repeat meaning in labels and shapes. Keep labels dark on pale surfaces. Confirm contrast in the actual host, including dark mode.

Keep a common reading direction and stable positions across related diagrams. Use plain verbs on edges. In structural maps use a solid arrow for a direct call, a dashed arrow labelled with the event for async delivery, and a labelled enclosure for ownership. Give static imports their own view and legend. In sequence diagrams preserve native return-arrow semantics. Keep body labels near 16 CSS pixels at display size. If labels shrink, split the view. Avoid gradients, glow, texture, decorative motion and redundant icons.

| Route | Author and retain | When unavailable |
|---|---|---|
| D2 | Group by domain, label protocols, save .d2 and SVG. Use stable IDs and human labels. | Ownership matrix with links |
| Mermaid | Use .mmd sequence, state or ER diagrams. Show alternate outcomes separately. Verify the host's supported syntax. | Numbered actor and action table |
| Graphviz | Generate DOT from verified edges. Cluster domains, filter a selected node's callers, preserve direction and link to a full edge list. | Filtered edge table |
| Excalidraw | Retain editable .excalidraw with restrained strokes, aligned shapes and numbered callouts. Export PNG or SVG. | Annotated before/after panels |
| Vega-Lite | Save .vl.json with approved aggregated data, units, dates, sample size and basis for comparisons. Render inline data with scripts/chart.mjs and keep a table beside the SVG. | Static table with units |
| Illustrastra | Retain the geometry script and labelled SVG. Show a scale or say schematic. | Labelled layer table |
| Visualize | Build a deterministic local HTML model with a keyboard-accessible input, prediction and reset. State assumptions. | Worked input and output trace |
| Isogram | Use the vector style, muted colours and one unit of work. Retain scene JS and HTML with a paused opening and numbered step sheet. | Numbered queue snapshots and actor timeline |
| Manim | Save Python source and captioned silent video. Trace a single example with stable variable names. Check TeX before using MathTex. | Static derivation with key frames |

## Worked example with Mermaid excluded

**When is shipping scheduled?** Orders can receive a broker acknowledgement before Fulfilment has even seen the event. In this fictional example, one order crosses the same boundary in three useful views.

- **Locate** the owners with a small D2 context map. Retain the same names in the walkthrough below.
- **Trace** one event with a Markdown swimlane table. Read down for time and across for responsibility. Leave a cell empty when that actor does nothing.
- **Diagnose** delayed delivery with two labelled Excalidraw panels. Keep the actors in the same positions. Change only the pending message and the shipment record. Use the table as the text equivalent.

| Step | Orders | Broker | Fulfilment |
|---|---|---|---|
| 1 | Publishes OrderAccepted v2 | Accepts the event | |
| 2 | Receives acknowledgement | Holds the event | |
| 3 | | Delivers the event | Receives it |
| 4 | | | Schedules shipment |

Ask the reader to stop at step 2. Is the shipment scheduled yet? They should be able to identify the missing consumer evidence and find the handler test. On a real page verify the broker guarantee, link both ends and label any unknowns. If a separate sketch adds nothing beyond the table, omit it.

For change impact use a Graphviz reverse-dependency slice only when there are verified dependency edges. Label it separately from delivery order. A latency chart needs observations and units. A hypothetical delay is better explained by two snapshots.
