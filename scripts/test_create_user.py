from users.forms import UserRegistrationForm

form_data = {
    'username': 'test_user_42',
    'first_name': 'Test',
    'last_name': 'User',
    'email': 'test42@example.com',
    'phone_number': '9998887777',
    'password1': 'StrongPass!23',
    'password2': 'StrongPass!23'
}
form = UserRegistrationForm(form_data)
print('valid?', form.is_valid())
print('errors', form.errors)
if form.is_valid():
    user = form.save()
    print('created', user.username)
else:
    print('not created')
