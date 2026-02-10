# Delete database

```powershell
Remove-Item db.sqlite3

# Delete all migrations in all apps (keep __init__.py only)
# Run this for each app:
Get-ChildItem apps/core/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/accounts/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/clients/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/formations/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/etudes/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/financial/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/resources/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
Get-ChildItem apps/reporting/migrations/*.py | Where-Object {$_.Name -ne "__init__.py"} | Remove-Item
```

# Now create migrations in dependency order

```powershell
python manage.py makemigrations core
python manage.py makemigrations accounts clients
python manage.py makemigrations resources
python manage.py makemigrations formations etudes
python manage.py makemigrations financial reporting
python manage.py migrate
```
