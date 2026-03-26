@echo off
echo ========================================
echo    TravelEmotion - Khoi dong he thong
echo ========================================
echo.
echo LUU Y: Hay dam bao Neo4j Desktop da Start database truoc!
echo.
pause

echo [1/2] Khoi dong Backend Django...
start "TravelEmotion Backend" cmd /k "cd /d D:\workspace\neo4j\nckh\travel_web\travel_emotion_backend && venv\Scripts\activate && pip install -r requirements.txt --quiet && python manage.py runserver"

echo Cho backend khoi dong (8 giay)...
timeout /t 8 /nobreak > nul

echo [2/2] Khoi dong Frontend React...
start "TravelEmotion Frontend" PowerShell -Command "Start-Process PowerShell -ArgumentList '-NoExit', '-Command', 'cd D:\workspace\neo4j\nckh\travel_web\travel_emotion_frontend; npm start' -Verb RunAs"

echo.
echo ========================================
echo  He thong dang khoi dong!
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:3000
echo  Admin:    http://localhost:3000/admin
echo ========================================
echo.
echo Nhan phim bat ky de dong cua so nay...
pause > nul
