# Phase 2: Attractor-Inspired Platform Layer

This phase extends the current AI POC into a reusable team platform pattern.

## Goal

Move from single POC service to a standardized internal AI platform model that teams can reuse with guardrails.

## Scope

- Keep existing APIs (`/v1/ask`, `/v1/optimize-prompt`, `/v1/traces/{trace_id}`)
- Add model-routing abstraction for local/cloud policy
- Add evaluation gates for release quality checks
- Add prompt/version registry pattern
- Add policy guardrails for tool and data access

## Proposed Components

1. **Gateway API**
   - Entry point for AI requests
   - Enforces auth, quotas, and request metadata

2. **Agent Runtime Loop**
   - Standardized step loop: plan -> tool -> reflect -> answer
   - Configurable max steps and timeout

3. **Model Router**
   - Route by policy:
     - local models for low-risk compression/classification
     - stronger models for complex reasoning
   - Capture cost and latency per route

4. **Prompt Registry**
   - Version system prompts and templates
   - Store owner, version, change summary, and rollout status

5. **Evaluation Gate**
   - Run dataset before release
   - Minimum quality and latency threshold for deploy approval

6. **Observability + Governance**
   - Trace IDs across all hops
   - Tool-call audit events
   - Retention and redaction policy for sensitive inputs

## Suggested Milestones

### Milestone A: Platform Contracts (1 week)
- Define request/response contracts for runtime loop
- Define tool schema contracts
- Add centralized config for limits and routing

### Milestone B: Runtime + Router (1-2 weeks)
- Implement generic loop executor
- Add provider routing policy
- Add per-request policy tags (risk, sensitivity, budget)

### Milestone C: Quality Gates (1 week)
- Expand eval dataset
- Add release gate script:
  - quality >= target
  - latency <= target
  - cost <= target

### Milestone D: Team Onboarding Kit (1 week)
- Starter template for new use cases
- Internal docs: how to onboard a use case in < 1 day

## Example KPIs

- Onboarding time for new AI use case: < 1 day
- Prompt regression rate: down by 50%
- Median latency: within SLA
- Cost per request: visible and optimized by route policy
- Production incidents from AI flows: reduced via gates and guardrails

## Out of Scope in Phase 2

- Full UI product experience
- Multi-region deployment topology
- Long-term memory architectures beyond basic retrieval patterns
