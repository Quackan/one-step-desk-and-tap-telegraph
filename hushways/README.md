# Hushways

[Try the venue](https://quackan.github.io/one-step-desk-and-tap-telegraph/hushways/) · [Open Agentic Web reference](https://github.com/cognizant-ai-labs/agentic-web)

At an arts festival, a four-minute walk through the arena can be harder than ten minutes through the gardens. Hushways lets a visitor choose that trade-off on a fictional seven-place site. It uses sample timing and noise grades. It makes no health or real accessibility guarantees.

## Try it
1. Pick Fastest to cinema. Four minutes, with stairs.
2. Type “Step free to cinema in 5 minutes”. Six is the lower bound. The planner asks before relaxing the time limit.
3. Close Arena – Pier and try again. The lower bound moves to seven.
4. Reset and request the one-time partner check. Decline to stay entirely local. Approve to load the named rest guide from an independent web origin. Watch the agent trace below the directions.

## How it works

The browser loads agent-manifest.json, network.json (resolved HOCON) and links.json. The Concierge delegates the visitor request to Navigator, which invokes the read-only website_compare_walks site action. A domain-specific lexical router, implemented in router.js, replaces the hosted inference method in a subclass of the challenge's Apache-licensed Engine. It is a deterministic intent parser with an exact graph optimizer, not a general LLM. No API key, telemetry or paid service. English place names, minute limits, stair constraints and quiet/fast preferences are supported. Other wording may be missed. Controls show the actual constraints.

The optional second network lives in pavilion/ and is served via raw.githubusercontent.com. The reference runtime first requests consent, then loads the exact manifest entry and executes it here. Its input consists of route IDs. A refusal leaves the route usable. There are no private context fields or remote writes. No personal data is needed. The model is intentionally specific to these two graphs. The general runtime supports other providers, but the product doesn't expose key entry, arbitrary networks or arbitrary MCP servers.

The route tool considers all simple paths. It rejects closed paths and any forbidden stairs, then removes routes that exceed the time limit. Each remaining walk costs the sum of minutes times the square of the zone grade (0 to 3). The table keeps time/noise combinations that no other walk improves on both dimensions. Crowds raise grades near the tea room and pier, capped at 3. Loud minutes count grades 2 and 3. Ties go to shorter paths. Exhaustive search suits this tiny map. For large sites use a nondominated-label search with a time budget.

## Reproduce

From this directory run python -m http.server 8471 --bind 127.0.0.1 and open http://127.0.0.1:8471/. In a second shell run node test.mjs with Node 24. The suite checks 6,048 combinations of access constraints, closures, destinations, crowds and time budgets. It also runs real agent turns and intercepts the partner fetch with a local fixture to test consent. Denial must cause zero partner requests. The two sites are a demonstration under the same publisher, not an endorsement or real festival.

## Credits

Original site, data, artwork, written content, adapter and tests produced with ChatGPT / Codex. Browser engine modules from Cognizant AI Lab's agentic-web project, skills/agentify-website/runtime. See runtime/NOTICE, runtime/LICENSE.txt and runtime/README.md. Only the modules for manual execution are included. No third-party model or user testing is claimed.