$basePath = "HKCU:\Software\Classes\CLSID"

try {
    $keys = Get-ChildItem -LiteralPath $basePath -ErrorAction Stop
} catch [System.Management.Automation.ItemNotFoundException] {
    Write-Output "No IDM license data found."
    exit 3
} catch {
    Write-Error "Could not read IDM license data. $($_.Exception.Message)"
    exit 1
}

$removed = $false
try {
    foreach ($key in $keys) {
        $names = $key.Property
        if ($names -notcontains "MData" -and $names -notcontains "Therad") {
            continue
        }

        $licenseNames = $names | Where-Object { $_ -in "MData", "Therad", "Model" }
        Remove-ItemProperty -LiteralPath $key.PSPath -Name $licenseNames -ErrorAction Stop
        $removed = $true
    }
} catch {
    Write-Error "Could not complete IDM license data cleanup. $($_.Exception.Message)"
    exit 1
}

if ($removed) {
    Write-Output "IDM license data deleted successfully."
    exit 0
}

Write-Output "No IDM license data found."
exit 3
