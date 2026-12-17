# SPDX-License-Identifier: GPL-2.0-only
#Requires -Version 7.2
[CmdletBinding()]
param(
    [System.Net.IPAddress] $Address = [System.Net.IPAddress]::Parse('192.168.2.1'),
    [string] $OutputDirectory = (Join-Path $env:LOCALAPPDATA ('CeylonWRT\https\' + [guid]::NewGuid().ToString('N')))
)

$ErrorActionPreference = 'Stop'
if (-not $IsWindows) { throw 'This provisioning script requires Windows.' }
if ($Address.AddressFamily -ne [System.Net.Sockets.AddressFamily]::InterNetwork) { throw 'An IPv4 address is required.' }
$destination = [System.IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $destination) { throw 'Output directory must not already exist.' }

$null = New-Item -ItemType Directory -Path $destination
$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = [System.Security.AccessControl.DirectorySecurity]::new()
$acl.SetOwner($identity)
$acl.SetAccessRuleProtection($true, $false)
$rule = [System.Security.AccessControl.FileSystemAccessRule]::new($identity, 'FullControl', 'ContainerInherit, ObjectInherit', 'None', 'Allow')
$acl.AddAccessRule($rule)
Set-Acl -LiteralPath $destination -AclObject $acl

$caKey = [System.Security.Cryptography.RSA]::Create(3072)
$serverKey = [System.Security.Cryptography.RSA]::Create(2048)
$ca = $null
$server = $null
try {
    $sha256 = [System.Security.Cryptography.HashAlgorithmName]::SHA256
    $padding = [System.Security.Cryptography.RSASignaturePadding]::Pkcs1
    $now = [DateTimeOffset]::UtcNow
    $name = 'CN=CeylonWRT Local CA ' + [guid]::NewGuid().ToString('N').Substring(0, 12)
    $caRequest = [System.Security.Cryptography.X509Certificates.CertificateRequest]::new($name, $caKey, $sha256, $padding)
    $caRequest.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509BasicConstraintsExtension]::new($true, $true, 0, $true))
    $caRequest.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509KeyUsageExtension]::new([System.Security.Cryptography.X509Certificates.X509KeyUsageFlags]::KeyCertSign, $true))
    $caRequest.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509SubjectKeyIdentifierExtension]::new($caRequest.PublicKey, $false))
    $ca = $caRequest.CreateSelfSigned($now.AddMinutes(-5), $now.AddDays(370))

    $serverRequest = [System.Security.Cryptography.X509Certificates.CertificateRequest]::new(('CN=' + $Address.ToString()), $serverKey, $sha256, $padding)
    $serverRequest.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509BasicConstraintsExtension]::new($false, $false, 0, $true))
    $usage = [System.Security.Cryptography.X509Certificates.X509KeyUsageFlags]::DigitalSignature -bor [System.Security.Cryptography.X509Certificates.X509KeyUsageFlags]::KeyEncipherment
    $serverRequest.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509KeyUsageExtension]::new($usage, $true))
    $eku = [System.Security.Cryptography.OidCollection]::new()
    $null = $eku.Add([System.Security.Cryptography.Oid]::new('1.3.6.1.5.5.7.3.1'))
    $serverRequest.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509EnhancedKeyUsageExtension]::new($eku, $false))
    $san = [System.Security.Cryptography.X509Certificates.SubjectAlternativeNameBuilder]::new()
    $san.AddIpAddress($Address)
    $serverRequest.CertificateExtensions.Add($san.Build())
    $serial = [System.Security.Cryptography.RandomNumberGenerator]::GetBytes(16)
    $serial[0] = $serial[0] -band 0x7f
    $server = $serverRequest.Create($ca, $now.AddMinutes(-4), $now.AddDays(365), $serial)
    $utf8 = [System.Text.UTF8Encoding]::new($false)
    # The .cer is DER for Windows; the router expects PEM.
    [System.IO.File]::WriteAllBytes((Join-Path $destination 'ca.cer'), $ca.RawData)
    $pem = [System.Security.Cryptography.PemEncoding]::WriteString('CERTIFICATE', $server.RawData)
    [System.IO.File]::WriteAllText((Join-Path $destination 'server.crt'), $pem + "`n", $utf8)
    [System.IO.File]::WriteAllText((Join-Path $destination 'server.key'), $serverKey.ExportRSAPrivateKeyPem() + "`n", $utf8)
    $metadata = @{ address = $Address.ToString(); ca_thumbprint = $ca.Thumbprint; ca_sha256 = $ca.GetCertHashString([System.Security.Cryptography.HashAlgorithmName]::SHA256); server_sha256 = $server.GetCertHashString([System.Security.Cryptography.HashAlgorithmName]::SHA256); expires_utc = $server.NotAfter.ToUniversalTime().ToString('o') }
    [System.IO.File]::WriteAllText((Join-Path $destination 'metadata.json'), ($metadata | ConvertTo-Json), $utf8)
    [pscustomobject]@{ Directory = $destination; CaSha256 = $metadata.ca_sha256; ServerSha256 = $metadata.server_sha256; ExpiresUtc = $metadata.expires_utc }
} finally {
    if ($server) { $server.Dispose() }
    if ($ca) { $ca.Dispose() }
    $serverKey.Dispose()
    $caKey.Dispose()
}
