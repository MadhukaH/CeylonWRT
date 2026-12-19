# SPDX-License-Identifier: GPL-2.0-only
#Requires -Version 7.4
$ErrorActionPreference = 'Stop'
$dir = Join-Path ([IO.Path]::GetTempPath()) ('cwrt-test-' + [guid]::NewGuid().ToString('N'))
$chain = [Security.Cryptography.X509Certificates.X509Chain]::new()
try {
    $result = & "$PSScriptRoot/../scripts/new-local-https.ps1" -Address 192.0.2.10 -OutputDirectory $dir
    $ca = [Security.Cryptography.X509Certificates.X509Certificate2]::new("$dir/ca.cer")
    $leaf = [Security.Cryptography.X509Certificates.X509Certificate2]::CreateFromPemFile("$dir/server.crt", "$dir/server.key")
    $chain.ChainPolicy.TrustMode = 'CustomRootTrust'
    $null = $chain.ChainPolicy.CustomTrustStore.Add($ca)
    $chain.ChainPolicy.RevocationMode = 'NoCheck'
    $null = $chain.ChainPolicy.ApplicationPolicy.Add([Security.Cryptography.Oid]::new('1.3.6.1.5.5.7.3.1'))
    if (!$chain.Build($leaf) -or !$leaf.HasPrivateKey) { throw 'Invalid TLS chain or key' }
    if (!$leaf.MatchesHostname('192.0.2.10', $false, $false) -or $leaf.MatchesHostname('192.0.2.11', $false, $false)) { throw 'Incorrect IP SAN' }
    if ($leaf.GetCertHashString('SHA256') -ne $result.ServerSha256 -or $ca.GetCertHashString('SHA256') -ne $result.CaSha256) { throw 'Fingerprint mismatch' }
    'Local HTTPS certificate checks passed'
} finally {
    $chain.Dispose()
    if ($leaf) { $leaf.Dispose() }
    if ($ca) { $ca.Dispose() }
    if (Test-Path -LiteralPath $dir) {
        foreach ($file in 'server.key','server.crt','ca.cer','metadata.json') {
            $path = Join-Path $dir $file
            if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path }
        }
        Remove-Item -LiteralPath $dir
    }
}
