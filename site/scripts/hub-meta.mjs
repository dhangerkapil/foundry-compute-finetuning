// Workshop board metadata. prepare-docs writes these fields into each page's front matter
// (hub_effort, hub_track, hub_time, hub_cost, hub_notebooks, hub_group), then builds the board on the
// home page from the generated pages' front matter. A page in a board tab with no entry here fails the build.
//
// effort: L = read or follow along; M = hands-on, no training job; H = hands-on with a training job or 90+ minutes.
// track:  A (payments and capital markets), B (banking and insurance) or both.
// time:   only where the page has no computed time; labs take theirs from the lab metadata block,
//         other pages default to a reading time computed from the page.
// cost:   labs and the Managed Compute and MAI pages: a short form of the page's own "Estimated cost" line.
//         Every USD figure must appear there.
// notebooks: rendered notebook pages (under docs/) that the topic runs.
// soon:   pages a tab will hold that are not on the site yet ({ page, title, description }). They show as
//         'Coming soon' cards with no link and no status. The build fails once a 'soon' page is built,
//         so its entry moves to HUB_PAGES when the page is published.

export const HUB_TABS = [
  { id: 'get-started', label: 'Get started', dirs: ['get-started'], pages: ['intro.md'], category: '/category/get-started', blurb: 'The overview, agenda, setup and readiness checks, cost and clean-up, and the environments.' },
  {
    id: 'fine-tuning', label: 'Fine-tuning', dirs: ['concepts', 'use-cases', 'labs', 'results'],
    pages: ['facilitator/capstone-decision-record.md', 'facilitator/capstone-worked-example.md'], category: '/fine-tuning',
    blurb: 'The concepts, six worked example use cases from financial services, the hands-on labs, the capstone and one scorecard per lab. Each lab explains the topic first, then gives numbered steps linked to the notebook or code they run.',
    groups: ['Concepts', 'Use cases', 'Labs: both tracks', 'Labs: Track A', 'Labs: Track B', 'Optional previews', 'Capstone', 'Results'],
    groupOf: { concepts: 'Concepts', 'use-cases': 'Use cases', results: 'Results', facilitator: 'Capstone' },
  },
  { id: 'managed-compute', label: 'Managed Compute', dirs: ['managed-compute'], category: '/category/managed-compute', blurb: 'Open-weight models on GPUs you deploy in Microsoft Foundry: deploy and call one, serve several LoRA adapters on one deployment, then measure its operations and cost.' },
  { id: 'mai', label: 'MAI models', dirs: ['mai'], category: '/category/mai-models', blurb: 'The Microsoft AI (MAI) models in Microsoft Foundry: what each one does, which one you can fine-tune, and how to call it. Lab 4, the first MAI fine-tuning run, is here as background.' },
  { id: 'facilitator', label: 'Facilitator guide', dirs: ['facilitator'], category: '/category/facilitator-guide', blurb: 'The runbook, per-lab notes and troubleshooting. The capstone template and worked example are in the Fine-tuning tab.' },
  { id: 'reference', label: 'Reference', dirs: ['reference'], category: '/category/reference', blurb: 'Sources, prices and limits, the harness API and command line, and the FAQ.' },
];

const nb = (p) => `notebooks/${p}.md`;

export const HUB_PAGES = {
  'intro.md': { effort: 'L', track: 'both' },
  'get-started/agenda.md': { effort: 'L', track: 'both' },
  'get-started/setup.md': { effort: 'M', track: 'both', time: '60 to 90 minutes' },
  'get-started/cost-and-cleanup.md': { effort: 'L', track: 'both' },
  'get-started/environments.md': { effort: 'L', track: 'both' },

  'concepts/m1-hill-climbing-machine.md': { effort: 'L', track: 'both' },
  'concepts/m2-customization-stack.md': { effort: 'L', track: 'both' },
  'concepts/01-when-to-fine-tune.md': { effort: 'L', track: 'both' },
  'concepts/02-training-types-and-where-they-run.md': { effort: 'L', track: 'both' },
  'concepts/03-governance-and-risk.md': { effort: 'L', track: 'both' },
  'concepts/04-reading-the-evidence.md': { effort: 'L', track: 'both' },
  'concepts/real-world-complexity.md': { effort: 'L', track: 'both' },
  'concepts/glossary.md': { effort: 'L', track: 'both' },

  'use-cases/uc1-extraction.md': { effort: 'L', track: 'both' },
  'use-cases/uc2-taxonomy-coding.md': { effort: 'L', track: 'both' },
  'use-cases/uc3-disputes.md': { effort: 'L', track: 'A' },
  'use-cases/uc4-settlement-exceptions.md': { effort: 'L', track: 'A' },
  'use-cases/uc5-complaints.md': { effort: 'L', track: 'B' },
  'use-cases/uc6-claims.md': { effort: 'L', track: 'B' },

  'labs/lab00.md': { effort: 'H', track: 'both', group: 'Labs: both tracks', cost: 'USD 40 SFT, USD 2.50 evaluation, shared host', notebooks: [nb('lab00/lab00_evaluate_first')] },
  'labs/lab01.md': { effort: 'H', track: 'both', group: 'Labs: both tracks', cost: 'About USD 42.50 per team plus a shared host', notebooks: [nb('lab01/lab01_extraction')] },
  'labs/lab02.md': { effort: 'H', track: 'both', group: 'Labs: both tracks', cost: 'About USD 42.50 per team', notebooks: [nb('lab02/lab02_coding')] },
  'labs/lab03a.md': { effort: 'M', track: 'A', group: 'Labs: Track A', cost: 'Tuned tokens plus a shared host', notebooks: [nb('lab03a_disputes/lab03a_dispute_intake')] },
  'labs/lab03b.md': { effort: 'M', track: 'A', group: 'Labs: Track A', cost: 'Tuned tokens plus a shared host', notebooks: [nb('lab03b_settlement/lab03b_settlement_intake')] },
  'labs/lab03c.md': { effort: 'M', track: 'B', group: 'Labs: Track B', cost: 'USD 0 on the guided path', notebooks: [nb('lab03c_complaints/lab03c')] },
  'labs/lab03d.md': { effort: 'M', track: 'B', group: 'Labs: Track B', cost: 'USD 0 on the guided path', notebooks: [nb('lab03d_claims/lab03d')] },
  'labs/lab02-preview.md': { effort: 'L', track: 'both', group: 'Optional previews', cost: 'USD 0', notebooks: [nb('lab02/lab02_preview_rft')] },
  'labs/day03-preview.md': { effort: 'M', track: 'both', group: 'Optional previews', cost: 'USD 0 offline', notebooks: [nb('preview/day03_programmed_training')] },
  'labs/lab06.md': { effort: 'M', track: 'both', group: 'Optional previews', cost: 'USD 0 offline; USD 5 optional integration estimate', notebooks: [nb('lab06/lab06_optional')] },
  'labs/rle-preview.md': { effort: 'M', track: 'both', group: 'Optional previews', cost: 'USD 0 offline; about USD 220 paid path', notebooks: [nb('rle01/rle01_fsi_desk')] },

  'managed-compute/mc-01-deploy-and-call.md': { effort: 'M', track: 'both', time: '50 minutes', cost: 'About USD 1.5 to 3 per run', notebooks: [nb('mc01/mc01_deploy_and_call')] },
  'managed-compute/mc-02-lora-multi-lora.md': { effort: 'M', track: 'both', time: '60 minutes', cost: 'About USD 9 to 13 per run', notebooks: [nb('mc02/mc02_lora_multi_lora')] },
  'managed-compute/mc-03-operations-economics.md': { effort: 'M', track: 'both', time: '45 minutes', cost: 'Saved evidence runs locally; live GPUs about USD 15.82 an hour', notebooks: [nb('mc03/mc03_operations_economics')] },
  'managed-compute/lab05-serving-choices.md': { effort: 'M', track: 'both', cost: 'Under USD 1', notebooks: [nb('lab05/lab05_serving_choices')] },

  'mai/mai-01-meet-the-mai-models.md': { effort: 'M', track: 'both', time: '30 minutes', cost: 'About USD 0.01 per run', notebooks: [nb('mai01/mai01_meet_the_mai_models')] },
  'mai/mai-02-fine-tune-mai-code-with-rft.md': { effort: 'M', track: 'both', time: '45 minutes', cost: "USD 0 offline; the build's RFT run cost USD 900", notebooks: [nb('mai02/mai02_rft_mai_code')] },
  'mai/mai-03-mai-agent-hill-climb.md': { effort: 'M', track: 'both', time: '50 minutes', cost: 'USD 0 offline', notebooks: [nb('mai03/mai03_agent_hillclimb')] },
  'mai/lab04-mai-code-repair.md': { effort: 'M', track: 'both', cost: 'No cost in review mode; the RFT run was about USD 50.00', notebooks: [nb('lab04/lab04_mai_code_repair')] },
  'mai/lab04-cost-model.md': { effort: 'L', track: 'both', cost: 'USD 0' },

  'results/lab00.md': { effort: 'L', track: 'both' },
  'results/lab01-track-a.md': { effort: 'L', track: 'A' },
  'results/lab01-track-b.md': { effort: 'L', track: 'B' },
  'results/lab02-track-a.md': { effort: 'L', track: 'A' },
  'results/lab02-track-b.md': { effort: 'L', track: 'B' },
  'results/round2-scoped.md': { effort: 'L', track: 'both' },
  'results/lab03a.md': { effort: 'L', track: 'A' },
  'results/lab03b.md': { effort: 'L', track: 'A' },
  'results/lab03c.md': { effort: 'L', track: 'B' },
  'results/lab03d.md': { effort: 'L', track: 'B' },
  'results/lab04.md': { effort: 'L', track: 'both' },

  'facilitator/runbook.md': { effort: 'M', track: 'both' },
  'facilitator/troubleshooting.md': { effort: 'L', track: 'both' },
  'facilitator/lab00-notes.md': { effort: 'L', track: 'both' },
  'facilitator/lab01-lab02.md': { effort: 'L', track: 'both' },
  'facilitator/lab03ab-notes.md': { effort: 'L', track: 'A' },
  'facilitator/lab03cd-notes.md': { effort: 'L', track: 'B' },
  'facilitator/lab04-notes.md': { effort: 'L', track: 'both' },
  'facilitator/lab06-notes.md': { effort: 'L', track: 'both' },
  'facilitator/capstone-decision-record.md': { effort: 'M', track: 'both', time: '75 minutes' },
  'facilitator/capstone-worked-example.md': { effort: 'L', track: 'both' },

  'reference/sources.md': { effort: 'L', track: 'both' },
  'reference/prices-and-limits.md': { effort: 'L', track: 'both' },
  'reference/harness-api.md': { effort: 'L', track: 'both' },
  'reference/harness-cli.md': { effort: 'L', track: 'both' },
  'reference/faq.md': { effort: 'L', track: 'both' },
  'reference/platform-status.md': { effort: 'L', track: 'both' },
};
