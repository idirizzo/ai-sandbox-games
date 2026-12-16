:: 1) порт занят нашим процессом
netstat -ano | findstr :8080

:: 2) сервер отвечает кодом 200
powershell -c "(Invoke-WebRequest http://127.0.0.1:8080).StatusCode"

:: 3) чужой путь отдаёт 404
powershell -c "(Invoke-WebRequest http://127.0.0.1:8080/x -ea SilentlyContinue).StatusCode"

:: 4) в HTML есть маркеры калькулятора
powershell -c "$r=Invoke-WebRequest http://127.0.0.1:8080; @('id=\"keys\"','data-key','CAT SHOOTER' ) | ForEach-Object { \"$_ : $($r.Content.Contains($_))\" }"
