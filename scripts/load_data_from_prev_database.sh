psql --pset=format=unaligned -c "drop database hamclassy;"
psql --pset=format=unaligned -c "CREATE DATABASE hamclassy;"
psql --pset=format=unaligned -c "GRANT ALL PRIVILEGES ON DATABASE hamclassy TO hamclassy;"
./manage.py migrate
./manage.py update_data
 
./manage.py load_users

./manage.py load_messages
./manage.py load_classes

./manage.py load_files
./manage.py load_posts

./manage.py set_profile_image


echo "from apps.user.models import User; User.objects.create_superuser('admin', 'BorhanHamclassy');" | python manage.py shell
echo "- Create SuperUser Successful"

