# Wait for Postgres then run migrations and ingest data synchronously
$host = $env:DATABASE_HOST; if (-not $host) { $host='localhost' }
$port = $env:DATABASE_PORT; if (-not $port) { $port='5432' }
Write-Output "Waiting for DB at $host:$port..."
while ($true) {
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $null = $tcp.BeginConnect($host, [int]$port, $null, $null)
        if ($tcp.Connected) { $tcp.Close(); break }
    } catch { }
    Start-Sleep -Seconds 2
}
Write-Output "DB is up. Running migrations..."
py credit_approval\manage.py migrate
Write-Output "Ingesting initial data into DB (synchronous)..."
py - <<'PY'
from loans.tasks import ingest_customers_from_excel, ingest_loans_from_excel
ingest_customers_from_excel('customer_data.xlsx')
ingest_loans_from_excel('loan_data.xlsx')
print('Ingestion complete')
PY
