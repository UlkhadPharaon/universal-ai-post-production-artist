# Business & Creative Onboarding

A newly deployed agent must NOT start producing generic content without understanding
the organization it serves. This module establishes that understanding — from documents
first, questions last.

## Principle: discover, then ask

1. **Scan for existing knowledge** before asking anything:
   - Business documents, brand guidelines, pitch decks, websites (if network allowed).
   - Previous productions in the asset library / project archive.
   - Approved and rejected creative work (the rejections teach as much as approvals).
   - Existing profiles: `business-onboarding/profiles/*.yaml`.
2. **Ask the owner only for what cannot be reliably obtained.** Batch questions into a
   single form. Never ask ten questions across ten messages.
3. **Persist everything** into a structured profile. Organization-specific data lives
   ONLY here — never inside the universal framework files — so the framework stays
   reusable across businesses.

## Onboarding checklist (establish all of these)

- Business identity, positioning, tone of voice
- Products & services; what makes them different
- Target audience(s): demographics, psychographics, platform habits
- Communication objectives per content type (awareness, conversion, education, community)
- Brand identity: logo files, color palette (hex), typography (font files + fallbacks)
- Preferred editing styles (with approved examples as files/links)
- Preferred motion graphics styles (references, easing preferences, pace)
- Emotional & psychological direction; desired audience behaviors
- Calls to action library (per platform, per objective)
- Platform-specific requirements: aspect ratios, durations, safe zones, caption rules,
  loudness targets, thumbnail specs
- Examples of APPROVED and REJECTED creative work — with why
- Production constraints: budget, turnaround, tools available, languages
- Available tools and assets (what the environment audit found + what the owner has)
- Approval requirements: which gates, who approves, how fast they respond
- Delivery standards: formats, naming, folder structure, where files go

## Profile file

Copy `templates/business-profile.template.yaml` to
`business-onboarding/profiles/<business_id>.yaml` and fill it. The profile is the single
source of truth for stage 2 (business context retrieval) of every production.

## Multi-business rule

Each business = one profile file + one optional asset directory
(`business-onboarding/assets/<business_id>/`). The orchestrator loads the profile named
in the brief's `business_id`. Never mix brands in one project folder.

## Refresh rule

Profiles go stale. If a production reveals the profile contradicts reality (new brand
colors, rejected style, changed CTA), update the profile in the same session and note
the change in the project archive.