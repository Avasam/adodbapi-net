# TEMPORARY CI diagnostic: run "adodbapitest.py --all --strict" $env:REPEATS times with
# $env:PY in the current folder, and count native crashes and other failures.
$crashes = 0; $failures = 0
for ($i = 1; $i -le [int]$env:REPEATS; $i++) {
    $out = & $env:PY adodbapitest.py --all --strict 2>&1 | Out-String
    $code = $LASTEXITCODE
    if ($out -match 'AccessViolation|Unhandled Exception|Fatal error') {
        $crashes++
        "run ${i}: CRASH (exit $code)"
        $out -split "`n" | Select-String -Pattern 'Exception|^\s+at System' | Select-Object -First 10
    } elseif ($code -ne 0) {
        $failures++
        "run ${i}: failed (exit $code)"
        $out.Substring([Math]::Max(0, $out.Length - 2000))
    } else {
        "run ${i}: ok"
    }
}
"$($env:LABEL): $crashes crashes, $failures other failures in $($env:REPEATS) runs"
if ($crashes -or $failures) { exit 1 }
