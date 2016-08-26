from django.contrib.auth.models import User
from .utils.general import create_token


def user_displayname(user):
	'''	Return the user's full name or the displayname (User model)
	'''
	# Return full name if method call is available
	if callable(getattr(user, 'get_full_name', None)):
		return user.get_full_name() or user.__unicode__()

	# Inspect object properties and return the best displayname match
	if getattr(user, 'name', None): return user.name
	elif getattr(user, 'first_name', None) and getattr(user, 'last_name', None):
		return '%s %s' % (user.first_name, user.last_name)
	elif getattr(user, 'first_name', None): return user.first_name
	elif getattr(user, 'last_name', None): return user.last_name

	# Return username for users where no other properties are available
	return user.username


def create_testuser(username, password=None, 
		fname='Guru', lname='Admin', email='admin@gurulabs.com',
		staff=False, suser=False, dbcommit=True):
	''' Create a user which appropriate for using in Django automated testing

		@input username : Username for the test user
		@input password (default=random string) : Password for the test user
		@input fname (default='Guru') : User first name
		@input lname (default='Admin') : User last name
		@input email (default='admin@gurulabs.com'): Email for the test user
		@input staff (default=False) : Whether the account should be a staff account
		@input suser (default=False) : Whether the account should be given 
			admin (superuser) access
		@input dbcommit (default=True) : Controls whether the user should be
			saved to the database.

		@returns : user_object, password
	'''
	if password is None: password = create_token(20)
	testuser = User.objects.create(username=username, first_name=fname, last_name=lname,
		is_staff=staff, is_superuser=suser, email=email)
	testuser.set_password(password)
	if dbcommit: testuser.save()
	return testuser, password