#!/bin/bash
set -e

/opt/mssql/bin/sqlservr &

echo "Esperando a que SQL Server esté listo..."
for i in {1..30}; do
  if /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P "$SA_PASSWORD" -Q "SELECT 1" &>/dev/null; then
    echo "SQL Server listo."
    break
  fi
  echo "Esperando... ($i/30)"
  sleep 2
done

if [ $i -eq 30 ]; then
  echo "SQL Server no inició a tiempo."
  exit 1
fi

echo "Ejecutando init.sql..."
/opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P "$SA_PASSWORD" -i /tmp/init.sql || true

wait
