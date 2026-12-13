"""Build lab05_serving_choices.ipynb from these cells, so the notebook stays reviewable."""
from pathlib import Path

import nbformat

md, code = nbformat.v4.new_markdown_cell, nbformat.v4.new_code_cell

CELLS = [
    md("# Lab 5: Serving choices\n\n"
       "Follow the participant guide, [docs/labs/lab05.md](../../docs/labs/lab05.md), beside this notebook.\n\n"
       "Every cell runs offline by default. Cells that call Azure run only when you set `RUN_CLOUD = True`. "
       "The cloud cells read your private `.env`. They create nothing and delete nothing."),
    code("import json, sys\n"
         "from pathlib import Path\n"
         "ROOT = Path.cwd().resolve()\n"
         "while not (ROOT / 'harness').exists():\n"
         "    ROOT = ROOT.parent\n"
         "sys.path[:0] = [str(ROOT / 'labs' / 'lab05'), str(ROOT / 'harness')]\n"
         "import serving_costs as sc\n"
         "RUN_CLOUD = False  # set True to call your own project (step 1 and step 4)\n"
         "print('Rates used, dated retail estimates:')\n"
         "for row in sc.rate_card():\n"
         "    print(f\"  {row['name']}: {row}\")"),
    md("## Step 1. Call a deployment with no fine-tuning\n\n"
       "Lab 0 left an untuned `gpt-oss-120b` deployment on Global Standard (serverless). "
       "The same client code calls a Managed Compute or adapter deployment. Only the deployment name changes. "
       "The billing does change: for any other deployment, `call_base.py` needs `--rate`, and "
       "`--rate none` for Managed Compute or adapter deployments, which bill GPU-hours, not tokens."),
    code("receipt_path = ROOT / 'evidence' / 'lab05' / 'base-call.json'\n"
         "if RUN_CLOUD:\n"
         "    import subprocess\n"
         "    subprocess.run([sys.executable, str(ROOT / 'labs/lab05/call_base.py'), '--deployment',\n"
         "                    'fsi-lab00-oss120b-b77a', '--out', str(ROOT / 'outputs/lab05/base-call.json')], check=True)\n"
         "    receipt_path = ROOT / 'outputs' / 'lab05' / 'base-call.json'\n"
         "receipt = json.loads(receipt_path.read_text(encoding='utf-8'))\n"
         "for row in receipt['results']:\n"
         "    print(f\"{row['input']!r} -> {row['output']!r} ({row['latency_seconds']} s)\")\n"
         "print(json.dumps(receipt['summary'], indent=2))"),
    md("## Step 2. Developer deployment: what one evaluation day costs\n\n"
       "A Developer deployment has per-token billing, no hourly hosting fee, a 24-hour life and no SLA. "
       "It is listed for the gpt-4.1 family and o4-mini, not for tuned gpt-oss-20b. "
       "The tuned rate below is only an illustration of the arithmetic."),
    code("items, tin, tout = 500, 1500, 150  # one evaluation run: test set size and tokens per item\n"
         "dev = sc.developer_cost(sc.TUNED_OSS20B_GLOBAL, items, tin, tout)\n"
         "std = sc.serverless_cost(sc.TUNED_OSS20B_GLOBAL, items, tin, tout, hosted_hours=24)\n"
         "for row in (dev, std):\n"
         "    print(f\"{row['option']}: tokens ${row['token_usd']:.3f} + hosting ${row['hosting_usd']:.2f} = ${row['total_usd']:.3f}\")"),
    md("## Step 3. Cost models and break-even\n\n"
       "Change the inputs to your own volume and tokens per item. Use measured token counts from your evidence pack."),
    code("items_per_month = 100_000\n"
         "input_tokens, output_tokens = 1500, 150\n"
         "gpu = sc.GPU_RATES['A100_80GB']\n"
         "for row in sc.compare(items_per_month, input_tokens, output_tokens, gpu=gpu):\n"
         "    print(f\"{row['option']}: ${row['total_usd']:,.2f} per month\")\n"
         "be = sc.break_even_items(sc.TUNED_OSS20B_GLOBAL, gpu, input_tokens, output_tokens)\n"
         "print(f'Break-even: about {be:,.0f} items per month on one always-on A100 instance')\n"
         "for row in sc.volume_table([1e4, 1e5, 1e6, 1e7, 2e7, 5e7], input_tokens, output_tokens, gpu=gpu):\n"
         "    print(row)"),
    code("# The same gpt-oss-20b on one A100, running only 8 hours a day on 22 working days\n"
         "hours = 8 * 22\n"
         "part_time = sc.managed_compute_cost(gpu, gpus_per_instance=1, instances=1, hours=hours)\n"
         "print(f\"One A100 for {hours} h: ${part_time['total_usd']:,.2f}\")\n"
         "for label, hosted in ((f'deployed only those {hours} h', hours), ('deployed all month', sc.HOURS_PER_MONTH)):\n"
         "    be = sc.break_even_items(sc.TUNED_OSS20B_GLOBAL, gpu, input_tokens, output_tokens,\n"
         "                             hours=hours, serverless_hours=hosted)\n"
         "    print(f\"Break-even if the tuned serverless deployment is {label}: {be:,.0f} items\")\n"
         "# A model that needs two GPUs per instance (the gpt-oss-120b 2 x A100 template) doubles the GPU cost.\n"
         "# Compare it only with that model's own serving rates, not with gpt-oss-20b's.\n"
         "print(f\"2 x A100 for {hours} h: ${sc.managed_compute_cost(gpu, gpus_per_instance=2, hours=hours)['total_usd']:,.2f}\")"),
    md("## Step 4. Check V4: Managed Compute quota (read-only)\n\n"
       "With `RUN_CLOUD = False` this cell shows the build's saved receipt, not your project."),
    code("v4_path = ROOT / 'evidence' / 'lab05' / 'v4-managed-compute.json'\n"
         "if RUN_CLOUD:\n"
         "    import subprocess\n"
         "    proc = subprocess.run([sys.executable, str(ROOT / 'labs/lab05/check_v4.py'), '--out',\n"
         "                           str(ROOT / 'outputs/lab05/v4.json')], capture_output=True, text=True)\n"
         "    if proc.returncode:\n"
         "        print(proc.stderr[-2000:])\n"
         "        raise RuntimeError('check_v4.py failed; the error is printed above')\n"
         "    v4_path = ROOT / 'outputs' / 'lab05' / 'v4.json'\n"
         "v4 = json.loads(v4_path.read_text(encoding='utf-8'))\n"
         "print('Source:', 'live check of your project' if RUN_CLOUD else 'saved build receipt, not live')\n"
         "print('Checked at', v4['checked_at'], 'in', v4['region'])\n"
         "for key, error in v4.get('errors', {}).items():\n"
         "    print(f'Could not read {key}: {error}')\n"
         "for row in v4.get('quota', []):\n"
         "    print(f\"{row['name']:40} used {row['used']} of {row['limit']}\")\n"
         "print('Verdict:', v4['verdict'])\n"
         "print('Managed Compute deployments:', [d['name'] for d in v4.get('managed_deployments', [])])"),
    md("## Step 5. Clean up\n\nThis notebook created nothing. If you deployed anything yourself, delete it now. "
       "Then check live that it is gone: set `RUN_CLOUD = True` and run step 4 again, or run "
       "`labs/lab05/check_v4.py`, or open the **Managed-compute** tab in the portal. "
       "The saved receipt that step 4 shows by default is from the build and cannot prove your cleanup."),
]


def build(path: Path) -> None:
    notebook = nbformat.v4.new_notebook(cells=CELLS)
    notebook.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (.venv)", "language": "python"}
    nbformat.write(notebook, path)


if __name__ == "__main__":
    build(Path(__file__).with_name("lab05_serving_choices.ipynb"))
