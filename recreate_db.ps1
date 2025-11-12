$env:PGPASSWORD = "iswms"
psql --host 127.0.0.1 -p 5434 -U postgres -d postgres -c "drop database if exists swapi"
psql --host 127.0.0.1 -p 5434 -U postgres -d postgres -c "create database swapi"
Write-Host "Database 'swapi' has been reset" -ForegroundColor Green