# Full ablation on the FEVER-100 sample. Run from the repo root:
#   powershell -ExecutionPolicy Bypass -File eval\run_ablation.ps1
# Each run appends a row to eval/experiments.csv and writes eval/results_<tag>.csv.
# If a run reports errors (rate limits), finish it with eval/retry_errors.py using the SAME flags.

$Data  = "eval/fever_100.csv"
$Pause = 2

function Run-Eval {
    python -m eval.run_eval --path $Data --pause $Pause @args
    if ($LASTEXITCODE -ne 0) { throw "run_eval failed: $args" }
}

function Compare-Runs($a, $b) {
    python -m eval.compare $a $b
    if ($LASTEXITCODE -ne 0) { throw "compare failed: $a vs $b" }
}

# 1. Reference points (no agents)
Run-Eval --tag no_agents_trusted --agents off --trusted on
Run-Eval --tag no_agents_open    --agents off --trusted off

# 2. Full agent pipeline
Run-Eval --tag agents_full --agents on --trusted on --planner on --loop on --critic on

# 3. Leave-one-out: what does each agent contribute?
Run-Eval --tag agents_no_planner --agents on --trusted on --planner off --loop on  --critic on
Run-Eval --tag agents_no_loop    --agents on --trusted on --planner on  --loop off --critic on
Run-Eval --tag agents_no_critic  --agents on --trusted on --planner on  --loop on  --critic off

# 4. Paired significance tests (McNemar) against the full agent run
Compare-Runs "eval/results_no_agents_trusted.csv" "eval/results_agents_full.csv"
Compare-Runs "eval/results_agents_no_critic.csv"  "eval/results_agents_full.csv"
Compare-Runs "eval/results_agents_no_planner.csv" "eval/results_agents_full.csv"
Compare-Runs "eval/results_agents_no_loop.csv"    "eval/results_agents_full.csv"