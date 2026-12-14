# Designing a visual engineering handbook

Use this playbook for a large documentation set. Read the [style and rendering guide](visual-guide.md) after the first planning pass. Apply the local-only rules in [SKILL.md](../SKILL.md) throughout.

## Plan a reading path

Start with two real jobs. For example, a new engineer needs to trace a submitted order. An on-call engineer needs to explain why it has not shipped. Give each a starting link on the home page. Both paths should converge on the same contract and source evidence.

| Reader task | First useful view | Another way to teach it | Evidence to gather |
|---|---|---|---|
| Locate ownership | D2 context map by capability | Linked responsibility matrix | Entry points, manifests, owner declarations |
| Follow a request | Actor lanes or Mermaid sequence | Numbered event ledger with one correlation ID | Handler calls, topics, retries and acknowledgement rules |
| Predict change impact | Graphviz reverse-dependency slice | Consumer by contract matrix | Imports, manifests, schemas, verified consumers |
| Diagnose a failure | Excalidraw before and after | Decision table with symptoms and next checks | Failure branches, logs with synthetic values, tests |
| Compare measurements | Vega-Lite distribution or small multiples | Sorted table with units and denominators | Dated results from equivalent workloads |
| Understand layout | Labelled Illustrastra cutaway | Offset and lifetime table | Struct definitions, dimensions, allocation sites |
| See a threshold | Visualize input and prediction controls | Worked boundary examples | Actual rule and boundary tests |
| Understand contention | Isogram queue steps | Three static snapshots with the same job highlighted | Enqueue, admission, cancellation and release |
| Check a calculation | Manim derivation | Annotated input, intermediate and result | Equations and a test vector |

These are alternatives. Select only those supported by the code and reader needs. Keep a useful repeated convention, such as a D2 ownership inset on every domain. Count that inset as one reused visual if it is the same source. Count separately authored maps separately. Do not count icons, decorations or duplicate SVG and PNG exports as additional teaching methods.

## Example for 60 repositories

Imagine six domains with ten repositories each. Verify the actual grouping before drawing. The site home shows capabilities and a searchable repository directory. Keep the 60-row inventory searchable and link each repo to a canonical owner page. A single diagram with 60 boxes makes the reader reconstruct every journey.

Pilot one slice through Orders, Messaging and Fulfilment. The [sample plan](../assets/visual-plan.json) excludes Mermaid. It illustrates these editorial choices using fictional paths.

1. The landing map answers where the boundary is. Limit the overview to relevant capabilities. Put repository detail one click deeper.
2. A numbered timeline shows the moment when the producer has an acknowledgement and the consumer still has work to do. Keep one order ID throughout.
3. A recovery comparison freezes that moment beside successful delivery. Annotate what changed, what remains durable and who can retry.
4. A reverse-dependency graph answers which consumers to check before changing the schema. Place static dependency evidence on its own page.
5. A small failure matrix pairs a symptom with a discriminator, a safe next check and the regression test. Link to the original handler and its caller, then back to the map.

After the pilot, ask whether a reader can find the owner, predict the next step, identify a failed handoff and locate a test without knowing repo names. Repair the first point where the route breaks. Expand by capability, with a shared glossary, stable contract IDs and backlinks. When work is split across agents, pass the same plan, exclusions, notation and ownership boundaries to every contributor. Reconcile the combined inventory before accepting any batch.

## Compose each walkthrough

Lead with one question and a one-sentence answer. Show the smallest useful visual at reading width. Explain where to start and which mark changes. Give a concrete example with one stable identifier. Pause at the critical decision and ask the reader to predict the result. Reveal a normal and an exceptional outcome with the same labels and arrangement. End with a source link, test or safe check, a parent link and a specific next question.

For narrow screens offer a numbered reading order and a full-size view. Keep meaning in text when motion, colour or scripts are unavailable. Keep diagrams editable and distinguish observed behaviour, inferred relationships and proposals. Do not use a chart to imply measurements that were never taken.

## Review the mix

Copy the sample plan beside the entry page in a dedicated handbook directory. Keep this separate from the workspace-wide atlas.json. Replace the fictional entries. Use one row per distinct teaching visual. Record its domain, reader question, purpose, visual form, tool, rationale, editable source and displayed output. For a native Markdown table the two paths can be identical. Use paths relative to the plan folder. List reusable figures once. Record exclusions with their canonical tool names. When another name is used for a renderer, include it in the exclusions too.

~~~sh
python3 "$S/scripts/visual_review.py" visual-plan.json
python3 "$S/scripts/visual_review.py" visual-plan.json --check-files
~~~

The checker reports counts by tool, form and domain. It requests review when a handbook uses one tool or form repeatedly, when one dominates mixed questions, or when one tool gets every job within a diverse domain. Three or more visuals with a single tool or form trigger a handbook review. In a mixed-purpose set of five or more, a share of 75% or more also triggers review. Domain checks apply to mixed purposes. These thresholds are editorial prompts. A coherent reference catalogue may legitimately use one renderer. Explain that decision or the user's constraint in the delivery report. Never pad the set to silence a warning.

Check the report against the actual pages, including inline fences, images, generator templates and fallback exports. An SVG extension cannot identify its authoring tool. With --check-files the checker reads registered Markdown fences, verifies nonempty local files and scans the plan directory for unregistered .d2, .dot, .gv, .mmd, .mermaid and .excalidraw files. It cannot identify a tool from a flattened image or judge whether a label is true. Review missing or misleading entries manually. Exit 0 means no automated findings, 1 means review concentration, 2 means invalid evidence, excluded tooling or missing files. The script is read-only. The separate [impact checker](maintenance.md) records review only after human or agent inspection.
