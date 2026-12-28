# Start Kundli Studio (Backend + Frontend)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm.cmd run dev"
