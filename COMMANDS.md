# أوامر المشروع

## تشغيل PostgreSQL
docker compose up -d
docker ps

## تشغيل Flask
flask --app run run

## بعد تعديل models.py
flask --app run db migrate -m "وصف التغيير"
flask --app run db upgrade

## عرض الجداول
docker exec -it task_manager_db psql -U task_user -d task_manager -c "\dt"

## عرض جدول معين
docker exec -it task_manager_db psql -U task_user -d task_manager -c "\d users"