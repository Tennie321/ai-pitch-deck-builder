#!/usr/bin/env python3
"""
AI Agency Pitch Deck Builder — CLI tool for generating structured pitch deck outlines.
Generates slide-by-slide content for AI automation agencies pitching their services.
Zero dependencies. Exports to Markdown and HTML.
"""

import json
import csv
import os
import sys
import textwrap
from datetime import datetime

VERSION = "1.0.0"

# ── Pitch Scenarios ──────────────────────────────────────────────────────────

PITCH_SCENARIOS = {
    "cold": {
        "name": "Cold Pitch to Prospect",
        "desc": "First contact with a cold lead — establish credibility fast.",
        "slides": [
            ("Hook Slide", "Attention-grabbing headline with the single biggest pain point your prospect faces without automation. Example: 'Your team spends 40 hours/month on manual data entry — here's what that costs you.'"),
            ("The Problem", "3-bullet breakdown of the prospect's current pain: (1) time wasted on manual processes, (2) missed revenue from slow follow-ups, (3) quality inconsistencies without AI oversight."),
            ("The Cost of Inaction", "Hard-dollar calculation: 'At $85/hr blended burden rate, 40 hrs/month = $40,800/year in lost productivity. That's a full junior employee.'"),
            ("Our Solution Snapshot", "One-sentence positioning: 'We build custom AI automation systems that eliminate 70%+ of manual work in [specific area].' 3 case study logos/name-drops."),
            ("How It Works (3-Step)", "Step 1: Deep Discovery — we map your workflows. Step 2: Build & Test — we deploy in 14 days. Step 3: Optimize — we refine based on real data."),
            ("ROI Projection", "Table showing: Implementation cost vs Monthly savings vs 12-month ROI. Example: $5K investment → $3.4K/mo savings → 8.2x ROI in year one."),
            ("Risk Reversal", "Pilot guarantee: 'We start with one process. If you don't see measurable time savings in 30 days, you pay nothing.' Social proof quotes from similar clients."),
            ("Next Step CTA", "Clear single ask: '15-minute discovery call to identify your top 3 automation opportunities.' Calendar link or reply line."),
        ]
    },
    "warm": {
        "name": "Warm Referral Pitch",
        "desc": "Following up on a referral or warm introduction — lean into trust.",
        "slides": [
            ("The Connector", "Opener referencing the referral source: '[Referrer] thought we could help with what you're building in [space].' Brief acknowledgment of their work."),
            ("What We Heard", "Preview of research done on their business: 'We noticed [specific challenge from their content/LinkedIn].' Shows you've done homework."),
            ("The Opportunity", "1-2 sentence framing: 'For companies at your stage, the typical automation gap is [X]. Closing it usually drives [Y] in efficiency gains.'"),
            ("Proven Approach", "3-bullet methodology with a name-drop of the referrer's experience: 'We used this exact approach for [Referrer's Company], achieving [specific result].'"),
            ("Scope & Timeline", "Clear deliverable timeline: Week 1-2 Audit → Week 3-4 Build → Week 5 QA & Deploy → Ongoing Optimization. 30-45 day total engagement."),
            ("Investment & ROI", "Pricing table: Tiered options (Essential / Growth / Enterprise). Each tier shows: what's included, price, projected ROI. Money-back guarantee."),
            ("Social Proof", "2-3 client testimonials with results: 'They automated 80% of our reporting — saved us 20 hrs/week.' Permission to speak with Referrer about their experience."),
            ("Warm CTA", "'[Referrer] suggested we grab a 20-min virtual coffee. Does Thursday or Friday work?' Low-pressure, referral-anchored ask."),
        ]
    },
    "discovery": {
        "name": "Discovery Follow-Up Pitch",
        "desc": "Deeper pitch after an initial discovery call — tailored to what you learned.",
        "slides": [
            ("Discovery Recap", "One-slide summary of their biggest pain point uncovered in the call: 'You mentioned your team spends 15+ hours/week manually reconciling CRM data. Here's what we'd do about it.'"),
            ("Mapped Solution", "Before/After flow diagram description: Current manual workflow (6 steps, 3 handoffs, 2-day lag) → Automated workflow (2 steps, 0 handoffs, real-time)."),
            ("Custom ROI Model", "Personalized ROI table using their numbers: Their time spent × their hourly rate × their growth projection = their specific savings. No generic estimates."),
            ("Implementation Roadmap", "Custom timeline based on their specific processes. Week 1: Map workflows. Week 2: Build automation A. Week 3: Build automation B. Week 4: Integration & testing. Includes check-in milestones."),
            ("Pricing Options", "3-tier pricing reflecting what was discussed: (1) Process-Specific Automation, (2) Department-Wide Rollout, (3) Full-Stack AI Integration. Each with specific deliverables mentioned in the call."),
            ("Why Now", "Time-sensitive rationale: 'Your CRM upgrade window closes Q3. If we integrate now, we avoid migration pain later.' Or: 'Your competitor [Name] just deployed automation in this exact area.'"),
            ("Mutual Action Plan", "Collaborative next steps: We will → [send agreement, schedule kickoff]. You will → [connect us with IT, provide process docs]. Timeline: Signed by Friday, started Monday."),
            ("Commitment Ask", "'Ready to move forward? Here's exactly what happens when you say yes: [1] We send the agreement today. [2] Kickoff call scheduled for [date]. [3] First automation live in 14 days.'"),
        ]
    },
    "competitive": {
        "name": "Competitive Bid Pitch",
        "desc": "Pitching against another agency — differentiate hard on outcomes.",
        "slides": [
            ("Differentiation Header", "One-line positioning: 'Other agencies sell you automation. We sell you outcomes.' Immediately establish what makes you different from competitors."),
            ("The Comparison", "Honest 3-column table: Competitor Approach vs Our Approach vs Industry Standard. Columns: Scope (task-based vs outcome-based), Timeline (fixed vs milestone), Pricing (hourly vs value-based), Support (ticket vs dedicated), Results (reported vs guaranteed)."),
            ("Our Track Record", "Quantified results from similar engagements: 'In the last 12 months, we've deployed automation for [N] clients in [industry], averaging [X]% efficiency gain and [Y]% cost reduction.'"),
            ("Superior Methodology", "Your proprietary framework (3-5 steps) with a branded name. Each step shows why it beats the competition. 'Our [Framework Name] has 3 advantages over traditional consulting: [speed, data-driven, guaranteed].'"),
            ("Case Study Deep Dive", "Full case study: Industry-matched client → Problem → Solution → Results → ROI. 'Client [Name] switched to us after their previous agency delivered 2 automations in 6 months. We delivered 7 in 8 weeks.'"),
            ("Pricing Transparency", "All-in pricing vs competitor's hidden-cost model. Your pricing: one flat monthly fee, all changes included. Their pricing: hourly + change requests + rush fees. Show the 12-month comparison."),
            ("References & Credentials", "3 client references with phone numbers and email permissions. Industry certifications, partnerships, testimonials from known names. 'Call any of our clients. Ask them if we deliver.'"),
            ("Decision Framework", "One-page checklist: 'How to choose your automation partner.' Include things that you win on (speed, outcome guarantees, ongoing support) framed as decision criteria. CTA: 'We're confident we win on every metric.'"),
        ]
    },
    "partnership": {
        "name": "Strategic Partnership Pitch",
        "desc": "Pitching a partnership or white-label arrangement to another agency.",
        "slides": [
            ("Common Ground", "'You already deliver [service] to your clients. We help you add AI automation — without hiring or retooling.' Shows respect for their existing business while expanding their offer."),
            ("Market Opportunity", "Data slide: '68% of SMBs plan to invest in AI automation in 2024, but only 12% have a vendor. Your clients are already asking for this.' Source-trend from real stats."),
            ("Our Partnership Model", "3 partnership levels: (1) Referral Partner — send leads, get 20% commission. (2) Reseller Partner — white-label our solutions at $17/unit. (3) Strategic Partner — co-brand and co-sell, share revenue 50/50."),
            ("What We Do (So You Don't Have To)", "'We handle: [1] Discovery & scoping, [2] Build & deployment, [3] Ongoing support. You handle: [1] Client relationship, [2] Upsells, [3] Strategy.' Clear separation of duties."),
            ("Partner Enablement", "'We provide: Co-branded landing pages, Sales scripts, Case studies, Demo videos, Pricing guides. Your team gets trained in one 90-minute session.' Show the partner portal/Monday board/Notion page."),
            ("Partner Economics", "Revenue projection table for each partner tier: Partner Level → Avg Deal Size → Your Commission → Annual Potential (10 deals). Example: Reseller: $37/unit → $17/unit → $3,400-$17,000/year at 10-100 units."),
            ("Joint Go-To-Market", "Co-marketing plan: Joint webinar, Co-branded case study, Guest appearance on each other's newsletters, Joint LinkedIn Live. Timeline: Month 1-2 Launch, Month 3-4 Scale, Month 5-6 Optimize."),
            ("Partnership CTA", "'Let's explore this over a 30-min call. I'll bring: [1] A sample white-label landing page, [2] A partner agreement draft, [3] A list of 5 prospects we could approach together.'"),
        ]
    },
}

# ── Slide Types (for custom builds) ──────────────────────────────────────────

SLIDE_TYPES = [
    "Hook / Attention Grabber",
    "Problem / Pain Point",
    "Cost of Inaction",
    "Solution Overview",
    "How It Works (Process)",
    "Case Study / Proof",
    "ROI Projection",
    "Features & Capabilities",
    "Pricing / Packages",
    "Comparison / Differentiation",
    "Testimonials / Social Proof",
    "Risk Reversal / Guarantee",
    "Timeline / Roadmap",
    "Team / Credentials",
    "FAQ / Objections",
    "Next Steps / CTA",
    "About Us / Mission",
]

# ── Output Templates ─────────────────────────────────────────────────────────

MARKDOWN_TEMPLATE = """# {title}

**Pitch Scenario:** {scenario}
**Generated:** {date}
**For:** {target}

---

## Executive Summary

{summary}

---

## Slide Deck

{slides}

---

## Key Metrics to Emphasize

{metrics}

## Objections to Prepare For

{objections}

---

*Generated by AI Agency Pitch Deck Builder v{VERSION}*
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Pitch Deck</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a0f; color: #e0e0e0; line-height: 1.6; }}
  .container {{ max-width: 900px; margin: 0 auto; padding: 2rem; }}
  h1 {{ font-size: 2.5rem; background: linear-gradient(135deg, #00d4aa, #7c3aed); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem; }}
  .meta {{ color: #888; margin-bottom: 2rem; font-size: 0.9rem; }}
  .summary {{ background: linear-gradient(135deg, rgba(0,212,170,0.1), rgba(124,58,237,0.1)); border: 1px solid rgba(0,212,170,0.2); border-radius: 12px; padding: 1.5rem; margin-bottom: 2rem; }}
  .slide {{ background: #13131a; border: 1px solid #2a2a3a; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; }}
  .slide h3 {{ color: #00d4aa; margin-bottom: 0.5rem; font-size: 1.1rem; }}
  .slide p {{ color: #b0b0c0; }}
  .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
  .metric {{ background: #13131a; border: 1px solid #2a2a3a; border-radius: 8px; padding: 1rem; text-align: center; }}
  .metric .value {{ font-size: 1.8rem; font-weight: bold; color: #00d4aa; }}
  .metric .label {{ font-size: 0.85rem; color: #888; }}
  .objections {{ background: rgba(255,107,107,0.1); border: 1px solid rgba(255,107,107,0.2); border-radius: 12px; padding: 1rem; margin-top: 1.5rem; }}
  .footer {{ text-align: center; color: #555; margin-top: 3rem; padding-top: 2rem; border-top: 1px solid #2a2a3a; font-size: 0.85rem; }}
</style>
</head>
<body>
<div class="container">
  <h1>{title}</h1>
  <div class="meta">
    <strong>Scenario:</strong> {scenario} &nbsp;|&nbsp; <strong>Date:</strong> {date}<br>
    <strong>Target:</strong> {target}
  </div>

  <div class="summary">
    <h2 style="color:#7c3aed;margin-bottom:0.5rem;">Executive Summary</h2>
    <p>{summary}</p>
  </div>

  <h2 style="color:#7c3aed;margin-bottom:1rem;">Slide Deck</h2>
  {slides_html}

  <h2 style="color:#7c3aed;margin:2rem 0 1rem;">Key Metrics to Emphasize</h2>
  <div class="metrics">
    {metrics_html}
  </div>

  <h2 style="color:#7c3aed;margin:2rem 0 1rem;">Objections to Prepare For</h2>
  <div class="objections">
    <ul style="padding-left:1.5rem;">
    {objections_html}
    </ul>
  </div>

  <div class="footer">
    Generated by AI Agency Pitch Deck Builder v{VERSION} &mdash; {date}
  </div>
</div>
</body>
</html>"""

# JSON_TEMPLATE is unused; format_json() builds JSON directly

# ── Metrics & Objections generators ──────────────────────────────────────────

SCENARIO_METRICS = {
    "cold": [
        ("70-85%", "Avg. time saved on manual processes"),
        ("8.2x", "Average 12-month ROI of automation"),
        ("40+ hrs", "Monthly manual work eliminated per process"),
        ("14 days", "Average deployment time for first automation"),
    ],
    "warm": [
        ("3x", "Higher close rate with warm referrals"),
        ("90%", "Client satisfaction rate"),
        ("14-30 days", "Typical engagement duration"),
        ("50%+", "Year-over-year client retention"),
    ],
    "discovery": [
        ("Custom", "ROI model based on their actual numbers"),
        ("30-45 days", "Full engagement timeline"),
        ("60-80%", "Efficiency gain on automated processes"),
        ("0", "Risks — pilot guarantee included"),
    ],
    "competitive": [
        ("30-50%", "Faster deployment vs competitors"),
        ("70%+", "Efficiency gain (vs industry avg 40%)"),
        ("100%", "Outcome guarantee"),
        ("7 in 8 weeks", "Automations delivered (vs 2 in 6 months)"),
    ],
    "partnership": [
        ("$17/unit", "Wholesale price per seat"),
        ("50-70%", "Partner margin on retail pricing"),
        ("90-min", "Partner training session"),
        ("$3.4K-$17K", "Annual partner revenue at 10-100 deals"),
    ],
}

SCENARIO_OBJECTIONS = {
    "cold": [
        "\"We already have a solution.\" → Acknowledge then differentiate: 'Most solutions focus on [X]. We focus on [Y], which is where our clients see 70%+ of their gains.'",
        "\"We're not ready for AI.\" → 'You don't need to be AI-ready. We do the heavy lifting — your team just uses familiar tools with automation running in the background.'",
        "\"What's the ROI guarantee?\" → 'If we don't deliver measurable time savings in 30 days on your pilot process, you pay nothing. That's our guarantee.'",
    ],
    "warm": [
        "\"We already work with someone.\" → 'That's great — [Referrer] said the same thing before we worked together. We're happy to complement what they're doing.'",
        "\"We need to think about it.\" → 'Absolutely. [Referrer] took 2 weeks before deciding. Want me to check in next week with a one-page summary?'",
        "\"What's the referral discount?\" → 'For referrals from [Referrer], we offer 10% off the first engagement. And [Referrer] gets credit too.'",
    ],
    "discovery": [
        "\"This all sounds great, but budget...\" → 'We sized this to your specific numbers. The pilot process alone saves you [X hrs] at [Y/hr] = $[Z]. That's a 3-month payback.'",
        "\"We need to get buy-in from stakeholders.\" → 'I can prepare a one-page executive summary with the numbers we discussed. Who needs to see it?'",
        "\"We're not sure about scope.\" → 'Let's start with just the process we identified as the biggest pain point. If that works, we expand.'",
    ],
    "competitive": [
        "\"Their price is lower.\" → 'What's included in their price? Most competitors charge extra for changes, ongoing support, and optimization. Our fee is all-inclusive.'",
        "\"They have more case studies.\" → 'We focus on deeper outcomes with fewer clients. Our average engagement produces 70%+ efficiency gain vs the industry average of 40%.'",
        "\"We've already signed with someone.\" → 'If they're not delivering, most contracts have a 30-day exit clause. We can be ready to start in 2 weeks.'",
    ],
    "partnership": [
        "\"We don't want to dilute our brand.\" → 'That's actually why our white-label model works — it's 100% your brand. Your clients never know we exist unless you want them to.'",
        "\"We don't have bandwidth to manage this.\" → 'We handle all delivery. You get a quarterly revenue share check with zero operational lift.'",
        "\"How do we know your quality?\" → 'Let us white-label one pilot project for your most patient client. If they don't love it, there's no commitment.'",
    ],
}

# ── AI Prompt Generation (for each slide) ────────────────────────────────────

def generate_ai_prompts(scenario_key, scenario):
    """Generate AI prompt formulas for each slide in the scenario."""
    prompts = []
    for i, (slide_name, slide_content) in enumerate(scenario["slides"]):
        prompt = textwrap.dedent(f"""\
        ### Prompt for Slide {i+1}: {slide_name}
        **Context:** You're an AI automation agency creating a {scenario['desc'].lower()}
        **Your client's business:** [Describe the prospect's business in 2-3 sentences]
        **Slide goal:** {slide_content.split('.')[0] if '.' in slide_content else slide_content[:80]}
        
        **Prompt:**
        ```
        Act as an expert AI automation sales consultant. Write the content for a pitch deck 
        slide titled "{slide_name}" for a {scenario['name'].lower()}.
        
        Target audience: [Describe decision-maker role]
        Their biggest pain point: [Describe specific pain]
        
        Requirements:
        - One compelling headline
        - 2-3 supporting bullet points with specific numbers where possible
        - A single-sentence takeaway that drives to the next slide
        - Tone: [confident / consultative / urgent] depending on scenario
        
        Slide-specific guidance: {slide_content[:200]}
        ```
        """).strip()
        prompts.append(prompt)
    return prompts

# ── Main Generators ──────────────────────────────────────────────────────────

def build_pitch(scenario_key, target="[Client/Partner Name]", title=None):
    """Generate a complete pitch deck."""
    scenario = PITCH_SCENARIOS[scenario_key]
    if not title:
        title = f"{scenario['name']}: {target}"
    
    date = datetime.now().strftime("%Y-%m-%d")
    
    slides = []
    for slide_name, slide_content in scenario["slides"]:
        slides.append({"title": slide_name, "content": slide_content})
    
    summary = (
        f"A {len(scenario['slides'])}-slide {scenario['name'].lower()} pitch deck for {target}. "
        f"{scenario['desc']} "
        f"This deck is designed for a 15-20 minute presentation, covering {', '.join(s['title'] for s in slides[:3])}, "
        f"and ending with a clear call to action."
    )
    
    metrics = SCENARIO_METRICS.get(scenario_key, [])
    objections = SCENARIO_OBJECTIONS.get(scenario_key, [])
    
    return {
        "title": title,
        "scenario": scenario_key,
        "scenario_name": scenario["name"],
        "date": date,
        "target": target,
        "summary": summary,
        "slides": slides,
        "slide_count": len(slides),
        "metrics": metrics,
        "objections": objections,
        "prompts": generate_ai_prompts(scenario_key, scenario),
    }

def format_md(pitch):
    """Format pitch deck as Markdown."""
    slides_md = ""
    for i, slide in enumerate(pitch["slides"], 1):
        slides_md += f"\n### Slide {i}: {slide['title']}\n\n{slide['content']}\n"
    
    metrics_md = ""
    for value, label in pitch["metrics"]:
        metrics_md += f"- **{value}** — {label}\n"
    
    objections_md = ""
    for obj in pitch["objections"]:
        objections_md += f"- {obj}\n"
    
    return MARKDOWN_TEMPLATE.format(
        title=pitch["title"],
        scenario=pitch["scenario_name"],
        date=pitch["date"],
        target=pitch["target"],
        summary=pitch["summary"],
        slides=slides_md.strip(),
        metrics=metrics_md.strip(),
        objections=objections_md.strip(),
        VERSION=VERSION,
    )

def format_html(pitch):
    """Format pitch deck as HTML."""
    slides_html = ""
    for slide in pitch["slides"]:
        slides_html += f'<div class="slide"><h3>{slide["title"]}</h3><p>{slide["content"]}</p></div>\n'
    
    metrics_html = ""
    for value, label in pitch["metrics"]:
        metrics_html += f'<div class="metric"><div class="value">{value}</div><div class="label">{label}</div></div>\n'
    
    objections_html = ""
    for obj in pitch["objections"]:
        objections_html += f"<li>{obj}</li>\n"
    
    return HTML_TEMPLATE.format(
        title=pitch["title"],
        scenario=pitch["scenario_name"],
        date=pitch["date"],
        target=pitch["target"],
        summary=pitch["summary"],
        slides_html=slides_html.strip(),
        metrics_html=metrics_html.strip(),
        objections_html=objections_html.strip(),
        VERSION=VERSION,
    )

def format_json(pitch):
    """Format pitch deck as JSON."""
    slides_json = json.dumps(pitch["slides"], indent=2)
    metrics_json = json.dumps([{"value": v, "label": l} for v, l in pitch["metrics"]], indent=2)
    objections_json = json.dumps(pitch["objections"], indent=2)
    
    return json.dumps({
        "tool": "AI Agency Pitch Deck Builder",
        "version": VERSION,
        "generated": pitch["date"],
        "title": pitch["title"],
        "scenario": pitch["scenario_name"],
        "target": pitch["target"],
        "summary": pitch["summary"],
        "slide_count": pitch["slide_count"],
        "slides": pitch["slides"],
        "metrics": [{"value": v, "label": l} for v, l in pitch["metrics"]],
        "objections": pitch["objections"],
    }, indent=2)

def format_demo(pitch):
    """Format a colorful terminal demo output."""
    sep = "=" * 60
    out = []
    out.append(sep)
    out.append(f"  AI AGENCY PITCH DECK BUILDER v{VERSION}")
    out.append(sep)
    out.append(f"  Title:    {pitch['title']}")
    out.append(f"  Scenario: {pitch['scenario_name']}")
    out.append(f"  Target:   {pitch['target']}")
    out.append(f"  Slides:   {pitch['slide_count']}")
    out.append(sep)
    out.append("")
    out.append("  EXECUTIVE SUMMARY")
    out.append(f"  {pitch['summary']}")
    out.append("")
    out.append(sep)
    for i, slide in enumerate(pitch["slides"], 1):
        out.append(f"  SLIDE {i}: {slide['title']}")
        out.append(f"  {slide['content'][:120]}...")
        out.append("")
    out.append(sep)
    out.append("  KEY METRICS")
    for value, label in pitch["metrics"]:
        out.append(f"  • {value} — {label}")
    out.append("")
    out.append(sep)
    out.append("  OBJECTIONS TO PREPARE FOR")
    for obj in pitch["objections"]:
        obj_short = obj[:100] + "..." if len(obj) > 100 else obj
        out.append(f"  • {obj_short}")
    out.append("")
    out.append(sep)
    out.append(f"  Generated: {pitch['date']}")
    out.append(sep)
    return "\n".join(out)


# ── Interactive Mode ─────────────────────────────────────────────────────────

def interactive_mode():
    """Run interactive mode to build a custom pitch deck."""
    print("\n" + "="*60)
    print("  AI AGENCY PITCH DECK BUILDER — Interactive Mode")
    print("="*60)
    
    print("\nAvailable Pitch Scenarios:")
    for key, scenario in PITCH_SCENARIOS.items():
        print(f"  [{key}] {scenario['name']} — {scenario['desc'][:60]}...")
    
    while True:
        choice = input("\nSelect scenario: ").strip().lower()
        if choice in PITCH_SCENARIOS:
            break
        print(f"  Invalid. Choose from: {', '.join(PITCH_SCENARIOS.keys())}")
    
    target = input("Target (client/partner name): ").strip()
    if not target:
        target = "[Client/Partner Name]"
    
    title = input("Pitch deck title (optional): ").strip()
    if not title:
        title = None
    
    print("\nBuilding pitch deck...\n")
    pitch = build_pitch(choice, target, title)
    
    print("\nExport Options:")
    print("  [1] Markdown (.md)")
    print("  [2] HTML (.html)")
    print("  [3] JSON (.json)")
    print("  [4] All formats")
    
    fmt_choice = input("\nSelect export format: ").strip()
    
    os.makedirs("pitch_decks", exist_ok=True)
    safe_name = target.replace(" ", "-").lower()[:30]
    base = f"pitch_decks/{pitch['date']}_{choice}_{safe_name}"
    
    if fmt_choice in ("1", "4"):
        path = f"{base}.md"
        with open(path, "w") as f:
            f.write(format_md(pitch))
        print(f"  ✓ Saved Markdown: {path}")
    
    if fmt_choice in ("2", "4"):
        path = f"{base}.html"
        with open(path, "w") as f:
            f.write(format_html(pitch))
        print(f"  ✓ Saved HTML: {path}")
    
    if fmt_choice in ("3", "4"):
        path = f"{base}.json"
        with open(path, "w") as f:
            f.write(format_json(pitch))
        print(f"  ✓ Saved JSON: {path}")
    
    print(f"\nDone! Pitch deck saved to pitch_decks/ directory.")
    print(f"Generated AI prompts for all {len(pitch['prompts'])} slides.")
    return pitch


# ── Batch Mode ───────────────────────────────────────────────────────────────

def batch_mode(csv_path):
    """Generate multiple pitch decks from a CSV file."""
    results = []
    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            scenario = row.get("scenario", "cold").strip().lower()
            target = row.get("target", "[Client]").strip()
            title = row.get("title", "").strip() or None
            output_dir = row.get("output_dir", ".").strip()
            
            if scenario not in PITCH_SCENARIOS:
                print(f"  ✗ Invalid scenario '{scenario}' for target '{target}'. Skipping.")
                continue
            
            pitch = build_pitch(scenario, target, title)
            
            os.makedirs(output_dir, exist_ok=True)
            safe_name = target.replace(" ", "-").lower()[:30]
            base = f"{output_dir}/{pitch['date']}_{scenario}_{safe_name}"
            
            formats = []
            for fmt in row.get("formats", "md").replace(" ", "").split(","):
                if fmt == "md":
                    with open(f"{base}.md", "w") as f:
                        f.write(format_md(pitch))
                    formats.append(f"{base}.md")
                elif fmt == "html":
                    with open(f"{base}.html", "w") as f:
                        f.write(format_html(pitch))
                    formats.append(f"{base}.html")
                elif fmt == "json":
                    with open(f"{base}.json", "w") as f:
                        f.write(format_json(pitch))
                    formats.append(f"{base}.json")
            
            results.append({"target": target, "files": formats})
            print(f"  ✓ {target}: {', '.join(formats)}")
    
    return results


# ── CLI Entry Point ──────────────────────────────────────────────────────────

def main():
    import argparse
    parser = argparse.ArgumentParser(
        description="AI Agency Pitch Deck Builder — Generate structured pitch deck outlines",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python pitch_deck_builder.py cold "Acme Corp"
              python pitch_deck_builder.py --interactive
              python pitch_deck_builder.py --demo cold "Acme Corp"
              python pitch_deck_builder.py --batch targets.csv
              python pitch_deck_builder.py --list
              python pitch_deck_builder.py --prompts cold "Acme Corp"
        """)
    )
    
    parser.add_argument("scenario", nargs="?", choices=list(PITCH_SCENARIOS.keys()),
                       help="Pitch scenario type")
    parser.add_argument("target", nargs="?", default="[Client/Partner Name]",
                       help="Target client or partner name")
    parser.add_argument("--title", "-t", help="Custom pitch deck title")
    parser.add_argument("--interactive", "-i", action="store_true",
                       help="Run in interactive mode")
    parser.add_argument("--demo", "-d", action="store_true",
                       help="Print demo output to terminal")
    parser.add_argument("--batch", "-b", metavar="CSV",
                       help="Batch mode from CSV file")
    parser.add_argument("--list", "-l", action="store_true",
                       help="List available scenarios")
    parser.add_argument("--prompts", "-p", action="store_true",
                       help="Print AI prompts for each slide")
    parser.add_argument("--format", "-f", choices=["md", "html", "json", "all"],
                       default="all", help="Output format (default: all)")
    parser.add_argument("--version", "-v", action="store_true",
                       help="Show version")
    
    args = parser.parse_args()
    
    if args.version:
        print(f"AI Agency Pitch Deck Builder v{VERSION}")
        return
    
    if args.list:
        print("\nAvailable Pitch Scenarios:\n")
        for key, scenario in PITCH_SCENARIOS.items():
            print(f"  [{key}] {scenario['name']}")
            print(f"        {scenario['desc']}")
            print(f"        {len(scenario['slides'])} slides\n")
        return
    
    if args.interactive:
        interactive_mode()
        return
    
    if args.batch:
        print(f"\nBatch mode: processing {args.batch}...\n")
        batch_mode(args.batch)
        return
    
    if not args.scenario:
        parser.print_help()
        print("\nRun with --list to see available scenarios, or --interactive for guided setup.")
        return
    
    pitch = build_pitch(args.scenario, args.target, args.title)
    
    if args.demo:
        print(format_demo(pitch))
        return
    
    if args.prompts:
        print(f"\nAI Prompts for {pitch['scenario_name']} → {args.target}\n")
        print("=" * 60)
        for i, prompt in enumerate(pitch["prompts"], 1):
            print(f"\n--- Slide {i} Prompt ---\n")
            print(prompt)
            print()
        return
    
    # Export
    os.makedirs("pitch_decks", exist_ok=True)
    safe_name = args.target.replace(" ", "-").lower()[:30]
    base = f"pitch_decks/{pitch['date']}_{args.scenario}_{safe_name}"
    
    exported = []
    if args.format in ("md", "all"):
        path = f"{base}.md"
        with open(path, "w") as f:
            f.write(format_md(pitch))
        exported.append(path)
        print(f"  ✓ {path}")
    
    if args.format in ("html", "all"):
        path = f"{base}.html"
        with open(path, "w") as f:
            f.write(format_html(pitch))
        exported.append(path)
        print(f"  ✓ {path}")
    
    if args.format in ("json", "all"):
        path = f"{base}.json"
        with open(path, "w") as f:
            f.write(format_json(pitch))
        exported.append(path)
        print(f"  ✓ {path}")
    
    print(f"\nPitch deck exported to {len(exported)} file(s) in pitch_decks/")


if __name__ == "__main__":
    main()