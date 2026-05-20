python -m venv venv
# Активация:
# Для Windows:
venv\Scripts\activate
# Для Mac/Linux:
source venv/bin/activate

pip install django djangorestframework django-cors-headers


python manage.py runserver


сделать категории так что бы админ мог их создавать и удалять и пользователь который набрал на опросе больше 10 голосов (стал популярнысм) мог тоже создавать свои категории и если пользователь удалит свой опрос что набрал сверх этих голосов то он впоследствии не мог бы создавать категории и не имел бы доступ даже к своей 