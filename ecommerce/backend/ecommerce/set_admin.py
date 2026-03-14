import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.contrib.auth import get_user_model

try:
    User = get_user_model()
    u = User.objects.filter(is_superuser=True).first()
    if u:
        u.set_password('admin123')
        u.save()
        print('Superuser exists:', u.username)
        print('Password set to: admin123')
    else:
        u = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print('Superuser created: admin')
        print('Password set to: admin123')
except Exception as e:
    print('Error:', e)
