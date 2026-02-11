@echo off
cd /d C:\Users\babsa\Desktop\pos
call venv\Scripts\activate
start http://127.0.0.1:9000
python manage.py runserver 127.0.0.1:9000
