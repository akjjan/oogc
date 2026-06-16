param(
    [double]$Timelimit = 60,
    [int]$Limit = 0,
    [string]$CondaEnv = "ogc2026",
    [string]$Workers = "1"
)

$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$AlgDir = Join-Path $RootDir "baseline-latest-oxXm57Lz\ogc2026\baseline"
$EvalScript = Join-Path $AlgDir "evaluate_training.py"
$Train1 = Join-Path $RootDir "training_set1\train"
$Train2 = Join-Path $RootDir "train-set2-UXyrUSG6\train"

conda run -n $CondaEnv python $EvalScript `
    --instance-dir $Train1 `
    --instance-dir $Train2 `
    --timelimit $Timelimit `
    --limit $Limit `
    --workers $Workers
