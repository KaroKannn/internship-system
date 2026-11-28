from django.contrib.auth.models import Group
from accounts.models import CustomUser

for n in ["Student", "Lecturer", "Admin"]:
    Group.objects.get_or_create(name=n)
print(Group.objects.all())

def mk(username, group, **kw):
    user, created = CustomUser.objects.get_or_create(username=username, defaults=kw)
    if created:
        user.set_password("Test12345!")
        user.save()
    user.groups.add(Group.objects.get(name=group))

mk("student1", "Student", student_id="6700000001", faculty="Engineering")
mk("lecturer1", "Lecturer", faculty="Engineering")
print(CustomUser.objects.values_list("username", flat=True))
