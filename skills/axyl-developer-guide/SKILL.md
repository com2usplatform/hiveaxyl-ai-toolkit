---
name: axyl-developer-guide
description: Use when implementing or modifying Axyl behavior that the skills included in this plugin do not cover. Before implementation, verify the requested behavior in the current official guide for the project's SDK.
metadata:
  short-description: Implement Axyl features from official Axyl guides
---

# Axyl Developer Guide

Use this skill to implement or modify Axyl behavior that the skills included in this plugin do not cover.

## Scope

- Prefer a feature-specific skill when one exists. For mixed requests, use that skill for the covered portion and this skill only for the uncovered Axyl behavior.
- This skill supports Axyl development across the product areas covered by the routing indexes, as well as other features documented in the current official guide for the project's SDK.
- Do not treat the absence of a feature-specific skill as evidence that Axyl does not support the requested feature.
- Do not implement Axyl SDK, API, console, permission, or callback behavior from memory. Verify the current official guide first.

## Official Documentation

The Axyl guide root is:

https://developers.hiveplatform.ai/axyl/

When implementation details are needed, identify whether the project uses the Unity SDK or JavaScript SDK before selecting the routing index:

- Unity SDK: [references/unity-product-guides.md](references/unity-product-guides.md)
- JavaScript SDK: [references/javascript-product-guides.md](references/javascript-product-guides.md)

Treat these references only as routing indexes; never implement from the index text alone. Do not substitute Unity documentation for JavaScript SDK behavior without verifying the JavaScript documentation.

## Workflow

1. Identify the requested Axyl product, feature, SDK or API surface, target platform, and existing project conventions. Determine whether the project uses the Unity SDK or JavaScript SDK from its dependencies, code, or explicit request; if unclear, verify before selecting documentation.
2. Read the routing index for the selected SDK and look for a matching product row.
3. Open the product guide URL if one is listed. If no matching product row or URL is listed, or if the linked page cannot be accessed or does not cover the requested behavior, search for the requested feature under the URL prefix specified in the selected SDK’s routing index.
4. Follow the documentation to the exact function, setup, configuration, callback, result-code, or platform-specific page required for the task. For Unity features that use an addon, follow the addon navigation instructions in the Unity routing index and verify the behavior on the relevant addon page.
5. If the requested behavior remains unverified after following the documentation lookup in steps 3–4, tell the user what could not be verified instead of guessing.
6. Implement using the verified names, types, call order, result handling, and prerequisites from the applicable SDK guide while preserving the project's existing architecture and style.

## Implementation Rules

- Match the SDK version, platform, engine, language, async model, and error-handling style already used by the project whenever possible.
- Include required initialization, console setup, permissions, platform configuration, and dependency changes when the guide requires them.
- Never invent an Axyl class, method, enum, parameter, callback, result code, endpoint, permission, or console setting.
- If two official pages conflict and the conflict affects correctness, report the conflict and avoid implementing the affected portion until it is resolved.
- If documentation requires user-side console configuration or credentials, make the code changes that are safe locally and clearly report what the user must configure outside the repository.

## Completion Notes

When finished, report:

- what was changed;
- which Axyl guide page or pages governed the implementation;
- any console, credential, platform, permission, or deployment setup the user still needs to complete;
- what was verified locally and what remains unverified.
